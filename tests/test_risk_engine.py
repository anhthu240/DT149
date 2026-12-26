import copy
import json

import pytest

from src import risk_engine as R
from src.parsers import nmap_parser
from tests.conftest import rec


def kpi(results, kid):
    return next(r for r in results if r.kpi_id == kid)


def test_nmap_rsh_family_names_are_normalised(policy):
    findings = [rec(512, "exec"), rec(513, "login"), rec(514, "shell"), rec(22, "ssh")]
    on, _ = R.evaluate(findings, policy)
    off, _ = R.evaluate(findings, policy, use_aliases=False)
    assert kpi(on, "KPI-1").value == 3 and kpi(off, "KPI-1").value == 0
    assert all("→" in reason for _, reason in kpi(on, "KPI-1").contributing)


def test_bindshell_not_added_silently(policy):
    on, _ = R.evaluate([rec(1524, "bindshell")], policy)
    assert kpi(on, "KPI-1").value == 0          # D1 still open: no post-hoc list change
    assert kpi(on, "KPI-2").value == 100.0      # but it is outside the approved baseline


def test_kpi2_ratio_and_unknown_service(policy):
    res, _ = R.evaluate([rec(22, "ssh"), rec(80, "http"), rec(8180, None), rec(21, "ftp")], policy)
    k2 = kpi(res, "KPI-2")
    assert (k2.numerator, k2.denominator, k2.value) == (2, 4, 50.0)
    assert any("unidentified" in reason for _, reason in k2.contributing)
    assert k2.status == R.THRESHOLD_NOT_DEFINED


def test_ssl_http_counts_as_https(policy):
    res, _ = R.evaluate([rec(443, "http", tunnel="ssl")], policy)
    assert kpi(res, "KPI-2").value == 0.0


def test_appetite_and_risk_status(policy):
    res, status = R.evaluate([rec(22, "ssh")], policy)
    assert kpi(res, "KPI-1").status == R.WITHIN and status == R.WITHIN
    res, status = R.evaluate([rec(23, "telnet")], policy)
    assert kpi(res, "KPI-1").status == R.EXCEEDED and status == R.EXCEEDED


def test_no_evidence_means_waiting(policy):
    res, status = R.evaluate([], policy)
    assert all(r.status == R.WAITING_FOR_EVIDENCE and r.value is None for r in res)
    assert status == R.UNKNOWN
    assert R.recommend({r.kpi_id: r.status for r in res}, policy).recommended is None


def test_undefined_policy_list(policy):
    p = copy.deepcopy(policy)
    p["high_risk_services"]["defined"] = False
    res, status = R.evaluate([rec(23, "telnet")], p)
    assert kpi(res, "KPI-1").status == R.POLICY_NOT_DEFINED and status == R.UNKNOWN


def test_threshold_not_defined_alone_is_unknown(policy):
    p = copy.deepcopy(policy)
    for k in p["kpis"]:
        k["appetite_operator"] = k["appetite_threshold"] = None
    _, status = R.evaluate([rec(23, "telnet")], p)
    assert status == R.UNKNOWN


def test_non_open_and_duplicates_ignored(policy):
    findings = [rec(23, "telnet"), rec(23, "telnet"), rec(21, "ftp", state="closed")]
    kept, notes = R.prepare_findings(findings)
    assert len(kept) == 1 and len(notes) == 2
    res, _ = R.evaluate(findings, policy)
    assert kpi(res, "KPI-1").value == 1


@pytest.mark.parametrize("status,expected", [(R.WITHIN, "O1"), (R.EXCEEDED, "O2"),
                                             (R.UNKNOWN, None), (R.THRESHOLD_NOT_DEFINED, None)])
def test_recommendation_rule(policy, status, expected):
    rec_ = R.recommend({"KPI-1": status}, policy)
    assert rec_.recommended == expected
    if expected:
        assert expected not in rec_.acceptable + rec_.not_recommended


def test_recommendation_is_not_a_side_effect(policy):
    before = json.dumps(policy, sort_keys=True)
    R.recommend({"KPI-1": R.EXCEEDED}, policy)
    assert json.dumps(policy, sort_keys=True) == before


@pytest.mark.parametrize("mutate,msg", [
    (lambda p: p["kpis"][0].update(appetite_operator="=="), "unknown appetite operator"),
    (lambda p: p["kpis"][0].update(appetite_threshold="0"), "must be a number"),
    (lambda p: p["kpis"][0].update(appetite_threshold=None), "both be set"),
    (lambda p: p["kpis"][0].update(rule="magic"), "unknown rule"),
    (lambda p: p["recommendation_rule"]["rules"][0].update(recommended="O9"), "unknown option"),
    (lambda p: p["recommendation_rule"].update(driver_kpi="KPI-9"), "is not a KPI"),
    (lambda p: p["kpis"].append(dict(p["kpis"][0])), "duplicate kpi_id"),
    (lambda p: p.pop("risk"), "missing 'risk'"),
])
def test_invalid_policy_detected(policy, mutate, msg):
    p = copy.deepcopy(policy)
    mutate(p)
    assert any(msg in e for e in R.validate_policy(p))


def test_load_policy_rejects_invalid_file(tmp_path, policy):
    p = copy.deepcopy(policy)
    p["kpis"][0]["appetite_operator"] = "~"
    f = tmp_path / "policy.json"
    f.write_text(json.dumps(p), encoding="utf-8")
    with pytest.raises(R.PolicyError):
        R.load_policy(f)


def test_shipped_policy_is_valid(policy):
    assert R.validate_policy(policy) == []
    assert policy["policy_history"][-1]["version"] == policy["policy_version"]


def test_official_kpi1_equals_independent_count(policy, official_xml):
    """Oracle: count high-risk services in the .nmap text file with the policy list + Nmap aliases."""
    import re
    names = set(policy["high_risk_services"]["services"])
    alias = policy["service_name_normalization"]["aliases"]
    count = 0
    for line in official_xml.with_suffix(".nmap").read_text(encoding="utf-8").splitlines():
        m = re.match(r"^\d+/tcp\s+open\s+(\S+)", line)
        if m:
            name = m.group(1).rstrip("?").lower()
            count += alias.get(name, name) in names
    res, _ = R.evaluate(nmap_parser.parse_file(official_xml).open_ports, policy)
    assert kpi(res, "KPI-1").value == count
