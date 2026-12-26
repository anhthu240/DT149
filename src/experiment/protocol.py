"""Load the pre-registered protocol and assign conditions reproducibly from a seed."""

from __future__ import annotations

import itertools
import json
import random
import re
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
EXPERIMENT_DIR = PROJECT_ROOT / "experiments"
PROTOCOL_PATH = EXPERIMENT_DIR / "protocol.json"
CONDITIONS = ("A", "B", "C")
DESIGNS = ("between", "within_latin")


class ProtocolError(ValueError):
    pass


def load_protocol(path: Path = PROTOCOL_PATH) -> dict:
    proto = json.loads(path.read_text(encoding="utf-8"))
    errors = validate_protocol(proto)
    if errors:
        raise ProtocolError("; ".join(errors))
    return proto


def validate_protocol(p: dict) -> list[str]:
    errs = []
    if p.get("design") not in DESIGNS:
        errs.append(f"design must be one of {DESIGNS}")
    if set(p.get("conditions", {})) != set(CONDITIONS):
        errs.append("conditions must be exactly A, B, C")
    if not isinstance(p.get("seed"), int):
        errs.append("seed must be an integer")
    if not p.get("scenarios"):
        errs.append("at least one scenario is required")
    if p.get("design") == "within_latin" and len(p.get("scenarios", [])) < 3:
        errs.append("within_latin needs ≥ 3 scenarios (one per condition) to avoid repeating a scenario")
    if not isinstance(p.get("time_limit_s"), int) or p.get("time_limit_s", 0) <= 0:
        errs.append("time_limit_s must be a positive integer")
    try:
        re.compile(p.get("participant_code_pattern", ""))
    except re.error:
        errs.append("participant_code_pattern is not a valid regex")
    return errs


def participant_index(code: str, protocol: dict) -> int:
    if not re.fullmatch(protocol["participant_code_pattern"], code or ""):
        raise ProtocolError(f"mã người tham gia không hợp lệ: {code!r}")
    n = int(re.sub(r"\D", "", code))
    if n < 1:
        raise ProtocolError("số thứ tự người tham gia bắt đầu từ 1")
    return n - 1


def _between_block(block: int, seed: int) -> list[str]:
    order = list(CONDITIONS)
    random.Random(seed * 10007 + block).shuffle(order)
    return order


def assign(code: str, protocol: dict) -> list[dict]:
    """Return the ordered task list [{position, condition, scenario_id}] for a participant."""
    idx = participant_index(code, protocol)
    seed, scenarios = protocol["seed"], protocol["scenarios"]
    if protocol["design"] == "between":
        cond = _between_block(idx // 3, seed)[idx % 3]
        return [{"position": 1, "condition": cond, "scenario_id": scenarios[idx % len(scenarios)]}]
    perms = list(itertools.permutations(CONDITIONS))            # 6 sequences = Williams design for 3 levels
    order = perms[idx % len(perms)]
    rot = (idx // len(perms)) % len(scenarios)
    scen = scenarios[rot:] + scenarios[:rot]
    return [{"position": i + 1, "condition": c, "scenario_id": scen[i % len(scen)]} for i, c in enumerate(order)]


def assignment_table(protocol: dict, n: int) -> list[dict]:
    pad = max(2, len(str(n)))
    return [{"participant": f"P{i:0{pad}d}", "tasks": assign(f"P{i:0{pad}d}", protocol)} for i in range(1, n + 1)]
