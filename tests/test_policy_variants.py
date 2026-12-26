"""Policy 1.2 stays the baseline; 1.3 (bindshell) is a separate analysis variant.
All expected numbers are derived from the evidence by counting, never typed in."""

import copy

import pytest

from src import decision as D
from src import risk_engine as R
from src import sync_check
from src.experiment import tasks


def _open_services(official_xml):
    from src.parsers import nmap_parser
    return nmap_parser.parse_file(official_xml).open_ports


def test_baseline_is_1_2_and_history_kept(policy):
    assert policy["policy_version"].startswith("1.2")
    assert [h["version"].split("-")[0] for h in policy["policy_history"]] == ["1.0", "1.1", "1.2"]
    assert "bindshell" not in policy["high_risk_services"]["services"]
    od = {d["id"]: d for d in policy["open_decisions"]}
    assert od["D2"]["status"] == od["D3"]["status"] == "CHƯA XÁC ĐỊNH"
    assert policy["kpis"][1]["appetite_threshold"] is None


def test_variant_does_not_touch_baseline(policy):
    before = copy.deepcopy(policy)
    v = R.apply_variant(policy, "1.3-bindshell-variant")
    assert policy == before
    assert v["policy_version"] == "1.3-bindshell-variant" and v["is_variant"]
    assert "bindshell" in v["high_risk_services"]["services"]
    with pytest.raises(R.PolicyError):
        R.apply_variant(policy, "9.9")


def test_variant_validation(policy):
    bad = copy.deepcopy(policy)
    bad["variants"][0]["version"] = bad["policy_version"]
    assert R.validate_policy(bad)
    bad = copy.deepcopy(policy)
    bad["variants"][0]["changes"] = {"drop_kpi": ["KPI-1"]}
    assert R.validate_policy(bad)


def test_sensitivity_counts_match_evidence(policy, official_xml):
    ports = _open_services(official_xml)
    aliases = policy["service_name_normalization"]["aliases"]
    hr = set(policy["high_risk_services"]["services"])
    literal = sorted(p.port for p in ports if p.service_name in hr)
    aliased = sorted(p.port for p in ports if aliases.get(p.service_name, p.service_name) in hr)
    with_bind = sorted(p.port for p in ports if aliases.get(p.service_name, p.service_name) in hr | {"bindshell"})
    rows = {r["role"]: r for r in D.sensitivity(D.snapshot_from_xml(), policy)}
    assert rows["lịch sử"]["ports"] == literal and rows["lịch sử"]["value"] == len(literal)
    assert rows["BASELINE"]["ports"] == aliased and rows["BASELINE"]["value"] == len(aliased)
    assert rows["biến thể"]["ports"] == with_bind and rows["biến thể"]["value"] == len(with_bind)
    assert 1524 in rows["biến thể"]["ports"] and 1524 not in rows["BASELINE"]["ports"]
    assert {r["recommended"] for r in rows.values()} == {D.build_brief(D.snapshot_from_xml(), policy)["action"]["recommended"]}


def test_digest_same_for_xml_and_sql_frames(policy, official_xml):
    from tests.test_decision import sql_like_frames
    xb = D.build_brief(D.snapshot_from_xml(), policy)
    sb = D.build_brief(D.snapshot_from_frames(sql_like_frames(D.snapshot_from_xml(), xb)), policy)
    assert D.brief_digest(sb) == D.brief_digest(xb)


def test_lock_detects_config_file_change(policy, official_xml, monkeypatch):
    brief = D.build_brief(D.snapshot_from_xml(), policy)
    task = tasks.load_task("S03")
    _, key = tasks.build(brief, task)
    lock = tasks.lock_record(brief, task, key)
    assert set(lock["locked_files_sha256"]) >= {"config/policy.json", "experiments/protocol.json", "experiments/tasks/S03.json"}
    assert tasks.verify_lock(lock, brief, key) == []
    real = tasks.file_hashes
    monkeypatch.setattr(tasks, "file_hashes", lambda s: {**real(s), "experiments/protocol.json": "0" * 64})
    assert any("protocol.json" in p for p in tasks.verify_lock(lock, brief, key))


@pytest.mark.parametrize("name", ["DT149", "master", "DT149_TEST;DROP", "prod_DT149_TEST"])
def test_sync_check_refuses_non_test_database(name, capsys):
    assert sync_check.main(["--server", "x", "--database", name]) == 2
