"""Lock the answer key BEFORE the first real session.

    python -m src.experiment.lock [--scenario S03] [--force]

Reads the current data source (SQL Server by default, or DT149_DATA_SOURCE=xml),
builds the Decision Brief, derives the answer key and writes
experiments/answer_keys/<scenario>.json with SHA-256 digests. Refuses to
overwrite an existing lock unless --force (re-locking must be reported).
"""

from __future__ import annotations

import argparse
import json
import sys

from src import data_source, decision, risk_engine
from src.experiment import tasks


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--scenario", default="S03")
    ap.add_argument("--force", action="store_true")
    args = ap.parse_args(argv)
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")

    policy = risk_engine.load_policy()
    state = data_source.readiness()
    if state["db_missing"]:
        print("[DT149] SQL Server chưa cấu hình:", ", ".join(state["db_missing"]))
        return 1
    snap = data_source.snapshot(state["source"], data_source.load_frames(state["source"]))
    brief = decision.build_brief(snap, policy)
    if brief["status"] != decision.READY:
        print("[DT149]", brief.get("reason"))
        return 1
    if brief["consistency"]["issues"]:
        print("[DT149] SQL Server lệch với policy hiện hành, đồng bộ trước khi khóa:")
        for i in brief["consistency"]["issues"]:
            print("  -", i)
        return 1
    task = tasks.load_task(args.scenario)
    _, key = tasks.build(brief, task)
    out = tasks.KEYS_DIR / f"{args.scenario}.json"
    if out.exists() and not args.force:
        print(f"[DT149] {out} đã tồn tại. Dùng --force nếu thật sự cần khóa lại (và ghi lý do trong báo cáo).")
        return 1
    tasks.KEYS_DIR.mkdir(parents=True, exist_ok=True)
    rec = tasks.lock_record(brief, task, key)
    out.write_text(json.dumps(rec, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"[DT149] Đã khóa đáp án {args.scenario}: {out} (digest {rec['answer_key_digest'][:16]})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
