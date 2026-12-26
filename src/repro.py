"""Reproducibility / stability / cost runs of the evidence pipeline (no participants involved).

    python -m src.repro [--runs 3] [--source xml|sqlserver|both]

Each run: parse the official Nmap XML (or read SQL Server, SELECT only) → KPI →
risk appetite → recommendation → trace, from scratch (caches cleared). Records
per-run wall time, peak Python memory, and the decision-brief digest; the
summary states whether all runs produced an identical brief. Also records the
sensitivity of KPI-1 to the Nmap service-name normalisation (1.0 literal, baseline, variants).
Output: experiments/pipeline_runs/<UTC timestamp>/ (config.json, runs.jsonl, summary.json, summary.md).
"""

from __future__ import annotations

import argparse
import hashlib
import json
import platform
import sys
import time
import tracemalloc
from datetime import datetime, timezone
from importlib import metadata
from pathlib import Path

from src import data_source, db, decision, evidence, risk_engine
from src.parsers import nmap_parser

PROJECT_ROOT = Path(__file__).resolve().parents[1]
OUT_ROOT = PROJECT_ROOT / "experiments" / "pipeline_runs"


def _sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _clear_caches() -> None:
    evidence._sha_cached.cache_clear()
    evidence._port_lines.cache_clear()
    evidence._service_details.cache_clear()


def one_run(source: str, policy: dict, k: int) -> dict:
    _clear_caches()
    tracemalloc.start()
    t0 = time.perf_counter()
    snap = data_source.snapshot(source, data_source.load_frames(source))
    t1 = time.perf_counter()
    brief = decision.build_brief(snap, policy)
    t2 = time.perf_counter()
    _, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    return {"run": k, "source": source, "status": brief["status"],
            "load_s": round(t1 - t0, 4), "evaluate_s": round(t2 - t1, 4), "total_s": round(t2 - t0, 4),
            "peak_mem_mib": round(peak / 2 ** 20, 2), "brief_digest": decision.brief_digest(brief),
            "n_open": brief["scanning"]["n_open"] if brief["status"] == decision.READY else None,
            "kpis": {x["kpi_id"]: x["value"] for x in brief["interpretation"]["kpis"]} if brief["status"] == decision.READY else {},
            "risk_status": brief["interpretation"]["appetite_status"] if brief["status"] == decision.READY else None,
            "recommended": brief["action"]["recommended"] if brief["status"] == decision.READY else None,
            "integrity": brief["scanning"]["integrity"]["status"] if brief["status"] == decision.READY else None,
            "consistency_issues": len(brief["consistency"]["issues"]) if brief["status"] == decision.READY else None}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--runs", type=int, default=3)
    ap.add_argument("--source", choices=["xml", "sqlserver", "both"], default="both")
    ap.add_argument("--out", type=Path, default=OUT_ROOT)
    args = ap.parse_args(argv)
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if args.runs < 3:
        print("[DT149] Đề tài yêu cầu tối thiểu 3 lần chạy.")
        return 2

    policy = risk_engine.load_policy()
    sources = ["xml", "sqlserver"] if args.source == "both" else [args.source]
    skipped = {}
    if "sqlserver" in sources and db.missing_config():
        skipped["sqlserver"] = "SQL Server chưa cấu hình: " + ", ".join(db.missing_config())
        sources.remove("sqlserver")
    if not sources:
        print("[DT149]", skipped)
        return 1

    xmls = nmap_parser.find_xml_files()
    config = {
        "started_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "runs": args.runs, "sources": sources, "skipped_sources": skipped,
        "policy_version": policy["policy_version"], "policy_sha256": _sha(risk_engine.POLICY_PATH),
        "evidence": {p.name: _sha(p) for p in xmls},
        "python": sys.version.split()[0], "platform": platform.platform(), "processor": platform.processor(),
        "packages": {p: metadata.version(p) for p in ("pandas", "streamlit", "pyodbc", "numpy", "scipy")},
        "seed": "không dùng: pipeline tất định (không có thành phần ngẫu nhiên)",
    }
    runs = [one_run(src, policy, k) for src in sources for k in range(1, args.runs + 1)]

    sens = decision.sensitivity(decision.snapshot_from_xml(), policy)

    by_src = {s: [r for r in runs if r["source"] == s] for s in sources}
    summary = {
        "identical_within_source": {s: len({r["brief_digest"] for r in rs}) == 1 for s, rs in by_src.items()},
        "identical_across_sources": len({r["kpis"].__repr__() + str(r["recommended"]) for r in runs}) == 1,
        "timing_s": {s: {"min": min(r["total_s"] for r in rs), "max": max(r["total_s"] for r in rs),
                         "mean": round(sum(r["total_s"] for r in rs) / len(rs), 4)} for s, rs in by_src.items()},
        "peak_mem_mib_max": max(r["peak_mem_mib"] for r in runs),
        "alias_sensitivity": sens,
    }
    out = args.out / datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    out.mkdir(parents=True, exist_ok=True)
    (out / "config.json").write_text(json.dumps(config, ensure_ascii=False, indent=2), encoding="utf-8")
    (out / "runs.jsonl").write_text("\n".join(json.dumps(r, ensure_ascii=False) for r in runs) + "\n", encoding="utf-8")
    (out / "summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    md = [f"# Lần chạy tái lập pipeline ({config['started_at']})", "",
          f"- Số lần chạy mỗi nguồn: {args.runs} · nguồn: {', '.join(sources)}" + (f" · bỏ qua: {skipped}" if skipped else ""),
          f"- Policy {config['policy_version']} (SHA-256 {config['policy_sha256'][:12]}…) · Python {config['python']} · {config['platform']}",
          "", "| Run | Nguồn | KPI | Rủi ro | Khuyến nghị | Toàn vẹn | Lệch DB | Thời gian (s) | Bộ nhớ đỉnh (MiB) | Digest |",
          "|---|---|---|---|---|---|---|---|---|---|"]
    md += [f"| {r['run']} | {r['source']} | {r['kpis']} | {r['risk_status']} | {r['recommended']} | {r['integrity']} | "
           f"{r['consistency_issues']} | {r['total_s']} | {r['peak_mem_mib']} | {r['brief_digest'][:12]} |" for r in runs]
    md += ["", f"- Kết quả giống hệt nhau giữa các lần chạy: {summary['identical_within_source']}",
           f"- KPI và khuyến nghị giống nhau giữa các nguồn: {summary['identical_across_sources']}",
           "", "## Độ nhạy theo phiên bản policy (tính lại từ cùng bằng chứng)", "", "| Policy | Vai trò | KPI | Giá trị | Port | Rủi ro | Khuyến nghị |", "|---|---|---|---|---|---|---|"]
    md += [f"| {v['policy']} | {v['role']} | {v['driver_kpi']} | {v['value']:g} | {', '.join(map(str, v['ports']))} | "
           f"{v['risk_status']} | {v['recommended']} |" for v in sens]
    (out / "summary.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print("\n".join(md))
    print(f"\n[DT149] Đã lưu: {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
