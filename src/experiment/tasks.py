"""Questions and the answer key, both resolved from the Decision Brief (no numbers written by hand)."""

from __future__ import annotations

import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

from src import decision
from src.experiment.protocol import EXPERIMENT_DIR
from src.parsers import nmap_parser

TASKS_DIR = EXPERIMENT_DIR / "tasks"
KEYS_DIR = EXPERIMENT_DIR / "answer_keys"
SCENARIO_CATALOG = nmap_parser.PROJECT_ROOT / "config" / "scenarios.json"


def load_task(scenario_id: str, tasks_dir: Path = TASKS_DIR) -> dict:
    return json.loads((tasks_dir / f"{scenario_id}.json").read_text(encoding="utf-8"))


def _catalog() -> list[dict]:
    return json.loads(SCENARIO_CATALOG.read_text(encoding="utf-8"))["scenarios"]


def _raw_files(raw_dir: Path) -> list[str]:
    return sorted(p.name for p in raw_dir.glob("*") if p.suffix in (".xml", ".nmap"))


def _choices(q: dict, brief: dict, raw_dir: Path) -> list[dict]:
    if "choices" in q:
        return q["choices"]
    src = q["choices_from"]
    if src == "risk_catalog":
        return [{"value": s["risk_id"], "label": f"{s['risk_id']} – {s['risk_title_vi']}"} for s in _catalog()]
    if src == "kpis_plus_none":
        return ([{"value": k["kpi_id"], "label": f"{k['kpi_id']} – {k['name_vi']}"} for k in brief["interpretation"]["kpis"]]
                + [{"value": "NONE", "label": "Không có chỉ số nào"}])
    if src == "raw_evidence_files":
        return [{"value": f, "label": f} for f in _raw_files(raw_dir)]
    raise ValueError(f"unknown choices_from {src!r}")


def _get(brief: dict, dotted: str):
    cur = brief
    for part in dotted.split("."):
        cur = cur[part]
    return cur


def _answer(q: dict, brief: dict) -> list:
    if "answer" in q:
        return [q["answer"]]
    src = q["answer_from"]
    driver = brief["action"]["driver_kpi"]
    k = next((x for x in brief["interpretation"]["kpis"] if x["kpi_id"] == driver), None)
    if src == "driver_kpi_value":
        return [k["value"]] if k and k["value"] is not None else []
    if src == "driver_ports":
        return sorted({c["port"] for c in k["contributing"]}) if k else []
    if src == "evidence_files":
        s = brief["scanning"]
        return [f for f in (s["evidence_file"], s.get("nmap_companion")) if f]
    return [_get(brief, src)]


def build(brief: dict, task: dict, raw_dir: Path = nmap_parser.NMAP_RAW_DIR) -> tuple[list[dict], dict]:
    """Return (questions for the UI, answer key). Questions carry no answers."""
    if brief.get("status") != decision.READY:
        raise ValueError("brief is not READY: no answer key can be built without evidence")
    questions, key = [], {}
    for section in ("comprehension", "traceability"):
        for q in task[section]:
            item = {k: v for k, v in q.items() if k not in ("answer", "answer_from", "answer_basis", "choices_from")}
            item["section"] = section
            if q["type"] == "choice":
                item["choices"] = _choices(q, brief, raw_dir)
            questions.append(item)
            correct = _answer(q, brief)
            if not correct:
                raise ValueError(f"{q['id']}: answer cannot be derived from the brief")
            if q["type"] == "choice" and not set(correct) <= {c["value"] for c in item["choices"]}:
                raise ValueError(f"{q['id']}: correct answer {correct} is not among the choices")
            key[q["id"]] = {"section": section, "type": q["type"], "correct": correct}
    a = brief["action"]
    if not a["recommended"]:
        raise ValueError("no reference option: recommendation rule gives no recommendation for this evidence")
    key["decision"] = {"reference": a["recommended"], "acceptable": a["acceptable"], "not_recommended": a["not_recommended"]}
    return questions, key


def key_digest(key: dict) -> str:
    return hashlib.sha256(json.dumps(key, sort_keys=True, ensure_ascii=False, default=str).encode("utf-8")).hexdigest()


LOCKED_FILES = ("experiments/protocol.json", "config/policy.json", "config/scenarios.json")


def file_hashes(scenario_id: str) -> dict[str, str]:
    root = nmap_parser.PROJECT_ROOT
    rels = list(LOCKED_FILES) + [f"experiments/tasks/{scenario_id}.json"]
    return {r: hashlib.sha256((root / r).read_bytes()).hexdigest() for r in rels}


def lock_record(brief: dict, task: dict, key: dict) -> dict:
    return {"scenario_id": task["scenario_id"], "task_version": task["task_version"],
            "locked_files_sha256": file_hashes(task["scenario_id"]),
            "locked_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "locked_from_source": brief.get("source"),
            "policy_version": brief["policy_version"], "brief_digest": decision.brief_digest(brief),
            "evidence_file": brief["scanning"]["evidence_file"], "evidence_sha256": brief["scanning"]["sha256"],
            "answer_key": key, "answer_key_digest": key_digest(key)}


def load_lock(scenario_id: str, keys_dir: Path | None = None) -> dict | None:
    keys_dir = keys_dir or KEYS_DIR
    p = keys_dir / f"{scenario_id}.json"
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else None


def verify_lock(lock: dict | None, brief: dict, key: dict) -> list[str]:
    if lock is None:
        return ["Chưa khóa đáp án (chạy: python -m src.experiment.lock)."]
    problems = []
    if lock["answer_key_digest"] != key_digest(key) or key_digest(lock["answer_key"]) != lock["answer_key_digest"]:
        problems.append("Đáp án tính từ dữ liệu hiện tại khác bản đã khóa.")
    if lock["brief_digest"] != decision.brief_digest(brief):
        problems.append("Dữ liệu/policy hiện tại khác lúc khóa (brief digest khác).")
    if lock["evidence_sha256"] != brief["scanning"]["sha256"]:
        problems.append("File bằng chứng khác lúc khóa.")
    if lock.get("policy_version") != brief["policy_version"]:
        problems.append("Phiên bản policy khác lúc khóa.")
    for rel, digest in (lock.get("locked_files_sha256") or {}).items():
        now = file_hashes(lock["scenario_id"]).get(rel)
        if now != digest:
            problems.append(f"{rel} đã thay đổi sau khi khóa.")
    return problems


def _norm_number(v):
    try:
        return float(str(v).strip().replace(",", "."))
    except (TypeError, ValueError):
        return None


def score(answers: dict, key: dict, chosen_option: str | None) -> dict:
    items = {}
    for qid, k in key.items():
        if qid == "decision":
            continue
        given = answers.get(qid)
        if k["type"] == "number":
            g = _norm_number(given)
            ok = g is not None and any(abs(g - float(c)) < 1e-9 for c in k["correct"])
        else:
            ok = given in k["correct"]
        items[qid] = bool(ok)
    comp = [v for q, v in items.items() if key[q]["section"] == "comprehension"]
    trace = [v for q, v in items.items() if key[q]["section"] == "traceability"]
    d = key["decision"]
    dq = 2 if chosen_option == d["reference"] else 1 if chosen_option in d["acceptable"] else 0 if chosen_option in d["not_recommended"] else None
    return {"items": items,
            "comprehension_pct": round(100 * sum(comp) / len(comp), 2) if comp else None,
            "traceability_pct": round(100 * sum(trace) / len(trace), 2) if trace else None,
            "decision_quality": dq}
