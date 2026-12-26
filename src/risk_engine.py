"""Map real open-port findings to KPIs and risk appetite using config/policy.json.

An open port is NOT a risk by itself. A finding only contributes to a KPI when a
policy list (high_risk_services / approved_service_baseline) has been defined by
the team. Until then KPIs stay POLICY_NOT_DEFINED and the risk stays UNKNOWN.

Everything here is a pure function of (findings, policy): no database, file
or network side effects, and no technical action is ever executed.
"""

from __future__ import annotations

import json
import operator
from dataclasses import dataclass, field
from pathlib import Path
from typing import Iterable

from src.parsers.nmap_parser import PortRecord

PROJECT_ROOT = Path(__file__).resolve().parents[1]
POLICY_PATH = PROJECT_ROOT / "config" / "policy.json"

WAITING_FOR_EVIDENCE = "WAITING_FOR_EVIDENCE"
POLICY_NOT_DEFINED = "POLICY_NOT_DEFINED"
THRESHOLD_NOT_DEFINED = "THRESHOLD_NOT_DEFINED"
WITHIN = "WITHIN"
EXCEEDED = "EXCEEDED"
UNKNOWN = "UNKNOWN"

_OPS = {"<=": operator.le, "<": operator.lt, ">=": operator.ge, ">": operator.gt, "=": operator.eq}
KNOWN_RULES = ("count_high_risk_open", "pct_open_outside_baseline")


class PolicyError(ValueError):
    """config/policy.json is inconsistent; no KPI should be computed from it."""


@dataclass
class KpiResult:
    kpi_id: str
    value: float | None
    status: str
    contributing: list[tuple[PortRecord, str]] = field(default_factory=list)  # (finding, matched rule)
    numerator: int | None = None
    denominator: int | None = None


def load_policy(path: Path = POLICY_PATH) -> dict:
    with path.open(encoding="utf-8") as fh:
        policy = json.load(fh)
    errors = validate_policy(policy)
    if errors:
        raise PolicyError("Invalid policy: " + "; ".join(errors))
    return policy


def validate_policy(policy: dict) -> list[str]:
    """Return a list of problems; empty list = usable policy."""
    errors: list[str] = []
    for key in ("policy_version", "risk", "kpis", "scenario", "decision_options"):
        if key not in policy:
            errors.append(f"missing '{key}'")
    if errors:
        return errors
    kpi_ids = [k.get("kpi_id") for k in policy["kpis"]]
    if len(set(kpi_ids)) != len(kpi_ids):
        errors.append("duplicate kpi_id")
    for k in policy["kpis"]:
        if k.get("rule") not in KNOWN_RULES:
            errors.append(f"{k.get('kpi_id')}: unknown rule {k.get('rule')!r}")
        op, thr = k.get("appetite_operator"), k.get("appetite_threshold")
        if (op is None) != (thr is None):
            errors.append(f"{k.get('kpi_id')}: appetite operator and threshold must both be set or both be null")
        if op is not None and op not in _OPS:
            errors.append(f"{k.get('kpi_id')}: unknown appetite operator {op!r}")
        if thr is not None and (isinstance(thr, bool) or not isinstance(thr, (int, float))):
            errors.append(f"{k.get('kpi_id')}: appetite threshold must be a number")
    codes = [o.get("code") for o in policy["decision_options"]]
    if len(set(codes)) != len(codes):
        errors.append("duplicate decision option code")
    rule = policy.get("recommendation_rule")
    if rule:
        if rule.get("driver_kpi") not in kpi_ids:
            errors.append(f"recommendation driver_kpi {rule.get('driver_kpi')!r} is not a KPI")
        driver = next((k for k in policy["kpis"] if k.get("kpi_id") == rule.get("driver_kpi")), None)
        if driver is not None and driver.get("appetite_threshold") is None:
            errors.append("recommendation driver KPI has no appetite threshold")
        for r in rule.get("rules", []):
            if r.get("when") not in (WITHIN, EXCEEDED):
                errors.append(f"recommendation rule for unknown status {r.get('when')!r}")
            for c in [r.get("recommended"), *r.get("acceptable", []), *r.get("not_recommended", [])]:
                if c not in codes:
                    errors.append(f"recommendation rule references unknown option {c!r}")
    for v in policy.get("variants", []):
        if v.get("version") == policy.get("policy_version"):
            errors.append("a variant must not reuse the baseline policy_version")
        unknown = set(v.get("changes", {})) - {"high_risk_services_add"}
        if unknown:
            errors.append(f"variant {v.get('version')}: unsupported changes {sorted(unknown)}")
    aliases = policy.get("service_name_normalization", {}).get("aliases", {})
    if not isinstance(aliases, dict):
        errors.append("service_name_normalization.aliases must be an object")
    return errors


def variant_versions(policy: dict) -> list[str]:
    return [v["version"] for v in policy.get("variants", [])]


def apply_variant(policy: dict, version: str) -> dict:
    """Return a NEW policy dict for an analysis variant (e.g. 1.3-bindshell-variant).

    The baseline policy object is never modified; variants are only for sensitivity analysis.
    """
    import copy
    var = next((v for v in policy.get("variants", []) if v["version"] == version), None)
    if var is None:
        raise PolicyError(f"unknown policy variant {version!r}")
    out = copy.deepcopy(policy)
    out.pop("variants", None)
    out["policy_version"] = var["version"]
    out["is_variant"] = True
    add = [s.strip().lower() for s in var.get("changes", {}).get("high_risk_services_add", [])]
    services = out["high_risk_services"]["services"]
    out["high_risk_services"]["services"] = services + [s for s in add if s not in services]
    errors = validate_policy(out)
    if errors:
        raise PolicyError("Invalid variant: " + "; ".join(errors))
    return out


def _service_set(policy_list: dict | None) -> set[str] | None:
    if not policy_list or not policy_list.get("defined"):
        return None
    return {s.strip().lower() for s in policy_list.get("services", [])}


def normalize_service(finding: PortRecord, policy: dict, use_aliases: bool = True) -> tuple[str, str]:
    """Return (canonical name used for matching, raw Nmap name).

    Nmap names 512/513/514 'exec'/'login'/'shell'; policy speaks of rexec/rlogin/rsh.
    An SSL-tunnelled http service is reported as name='http' tunnel='ssl' -> 'https'.
    """
    raw = (finding.service_name or "").strip().lower()
    if not use_aliases:
        return raw, raw
    norm = policy.get("service_name_normalization", {})
    name = raw
    if (getattr(finding, "tunnel", None) or "").lower() == "ssl" and raw == "http":
        name = "https"
    aliases = {k.strip().lower(): v.strip().lower() for k, v in norm.get("aliases", {}).items()}
    return aliases.get(name, name), raw


def _appetite(kpi_def: dict, value: float) -> str:
    op, threshold = kpi_def.get("appetite_operator"), kpi_def.get("appetite_threshold")
    if op is None or threshold is None:
        return THRESHOLD_NOT_DEFINED
    if op not in _OPS:
        raise PolicyError(f"Unknown appetite operator {op!r} for {kpi_def.get('kpi_id')}")
    return WITHIN if _OPS[op](value, threshold) else EXCEEDED


def prepare_findings(findings: Iterable[PortRecord]) -> tuple[list[PortRecord], list[str]]:
    """Keep only state=='open', drop exact duplicates (ip, protocol, port). Returns (findings, data-quality notes)."""
    notes: list[str] = []
    seen: set[tuple] = set()
    kept: list[PortRecord] = []
    for f in findings:
        if f.state != "open":
            notes.append(f"bỏ qua {f.ip_address} {f.protocol}/{f.port}: state={f.state}")
            continue
        key = (f.ip_address, (f.protocol or "").lower(), f.port)
        if key in seen:
            notes.append(f"bỏ qua bản ghi trùng {f.ip_address} {f.protocol}/{f.port}")
            continue
        seen.add(key)
        kept.append(f)
    return kept, notes


def _reason(base: str, canonical: str, raw: str) -> str:
    if raw and canonical != raw:
        return f"{base} (Nmap '{raw}' → '{canonical}')"
    return base


def evaluate_kpi(kpi_def: dict, open_findings: list[PortRecord], policy: dict,
                 use_aliases: bool = True) -> KpiResult:
    kpi_id = kpi_def["kpi_id"]
    if not open_findings:
        return KpiResult(kpi_id, None, WAITING_FOR_EVIDENCE)

    rule = kpi_def["rule"]
    if rule == "count_high_risk_open":
        high_risk = _service_set(policy.get("high_risk_services"))
        if high_risk is None:
            return KpiResult(kpi_id, None, POLICY_NOT_DEFINED)
        hits = []
        for f in open_findings:
            canonical, raw = normalize_service(f, policy, use_aliases)
            if canonical in high_risk:
                hits.append((f, _reason("service in high_risk_services", canonical, raw)))
        value = float(len(hits))
        num, den = len(hits), len(open_findings)
    elif rule == "pct_open_outside_baseline":
        baseline = _service_set(policy.get("approved_service_baseline"))
        if baseline is None:
            return KpiResult(kpi_id, None, POLICY_NOT_DEFINED)
        hits = []
        for f in open_findings:
            canonical, raw = normalize_service(f, policy, use_aliases)
            if canonical not in baseline:
                base = "service not in approved_service_baseline" if raw else "unidentified service (not in approved_service_baseline)"
                hits.append((f, _reason(base, canonical, raw)))
        value = round(len(hits) / len(open_findings) * 100, 2)
        num, den = len(hits), len(open_findings)
    else:
        raise PolicyError(f"Unknown KPI rule '{rule}' for {kpi_id}")

    return KpiResult(kpi_id, value, _appetite(kpi_def, value), hits, num, den)


def risk_status_of(results: list[KpiResult]) -> str:
    statuses = [r.status for r in results]
    if EXCEEDED in statuses:
        return EXCEEDED
    if WITHIN in statuses and all(s in (WITHIN, THRESHOLD_NOT_DEFINED) for s in statuses):
        return WITHIN
    return UNKNOWN


def evaluate(open_findings: list[PortRecord], policy: dict | None = None,
             use_aliases: bool = True) -> tuple[list[KpiResult], str]:
    """Return KPI results and the risk appetite status (WITHIN / EXCEEDED / UNKNOWN)."""
    policy = policy or load_policy()
    findings, _ = prepare_findings(open_findings)
    results = [evaluate_kpi(k, findings, policy, use_aliases) for k in policy["kpis"]]
    return results, risk_status_of(results)


@dataclass
class Recommendation:
    """Advisory output of the Action step. It never triggers any technical action."""
    driver_kpi: str
    driver_status: str
    recommended: str | None              # option code, e.g. 'O2'; None = no recommendation
    acceptable: list[str] = field(default_factory=list)
    not_recommended: list[str] = field(default_factory=list)
    reason: str = ""


def recommend(kpi_statuses: dict[str, str], policy: dict | None = None) -> Recommendation:
    """Pick O1/O2/O3 from the driver KPI's appetite status using policy['recommendation_rule'].

    kpi_statuses maps kpi_id -> status (WITHIN / EXCEEDED / ...).
    Only WITHIN and EXCEEDED produce a recommendation; anything else returns recommended=None.
    """
    policy = policy or load_policy()
    rule = policy["recommendation_rule"]
    driver = rule["driver_kpi"]
    status = kpi_statuses.get(driver, UNKNOWN)
    for r in rule["rules"]:
        if r["when"] == status:
            return Recommendation(driver, status, r["recommended"], list(r["acceptable"]),
                                  list(r["not_recommended"]), r["reason"])
    return Recommendation(driver, status, None, reason=rule["otherwise"])
