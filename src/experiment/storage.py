"""Append-only JSONL storage for task records (files only; never the SQL Server database)."""

from __future__ import annotations

import json
import os
from pathlib import Path

from src.experiment.protocol import EXPERIMENT_DIR

ENV_RESULTS_DIR = "DT149_RESULTS_DIR"
SCHEMA_VERSION = 1
REQUIRED = {
    "schema_version": int, "record_id": str, "participant": str, "is_pilot": bool, "condition": str,
    "scenario_id": str, "position": int, "design": str, "seed": int, "started_at": str, "submitted_at": str,
    "decision_time_s": (int, float), "timeout": bool, "chosen_option": str, "answers": dict, "scores": dict,
    "trace_time_s": (int, float), "confidence": int, "policy_version": str, "brief_digest": str,
    "answer_key_digest": str, "data_source": str, "app_build": str,
}


class RecordError(ValueError):
    pass


def results_dir() -> Path:
    return Path(os.getenv(ENV_RESULTS_DIR) or (EXPERIMENT_DIR / "results"))


def results_file(directory: Path | None = None) -> Path:
    return (directory or results_dir()) / "raw_results.jsonl"


def validate(rec: dict) -> list[str]:
    errs = []
    for k, t in REQUIRED.items():
        if k not in rec:
            errs.append(f"thiếu {k}")
        elif not isinstance(rec[k], t) or (t is int and isinstance(rec[k], bool)):
            errs.append(f"{k} sai kiểu")
    if errs:
        return errs
    if rec["condition"] not in ("A", "B", "C"):
        errs.append("condition không hợp lệ")
    if rec["decision_time_s"] < 0 or rec["trace_time_s"] < 0:
        errs.append("thời gian âm")
    if not 1 <= rec["confidence"] <= 5:
        errs.append("confidence ngoài 1–5")
    if rec["chosen_option"] not in ("O1", "O2", "O3"):
        errs.append("chosen_option không hợp lệ")
    for k in ("comprehension_pct", "traceability_pct"):
        v = rec["scores"].get(k)
        if v is None or not 0 <= v <= 100:
            errs.append(f"scores.{k} ngoài 0–100")
    return errs


def load(path: Path | None = None) -> list[dict]:
    path = path or results_file()
    if not path.exists():
        return []
    out = []
    for n, line in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
        if not line.strip():
            continue
        try:
            out.append(json.loads(line))
        except json.JSONDecodeError as exc:
            raise RecordError(f"{path.name} dòng {n}: JSON hỏng ({exc})") from exc
    return out


def append(rec: dict, path: Path | None = None) -> Path:
    errs = validate(rec)
    if errs:
        raise RecordError("; ".join(errs))
    path = path or results_file()
    if not rec["is_pilot"]:
        for old in load(path):
            if (not old.get("is_pilot") and old["participant"] == rec["participant"]
                    and old["scenario_id"] == rec["scenario_id"] and old["condition"] == rec["condition"]):
                raise RecordError(f"{rec['participant']} đã có bản ghi chính thức cho {rec['scenario_id']}/{rec['condition']}")
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(rec, ensure_ascii=False, sort_keys=True) + "\n")
    return path
