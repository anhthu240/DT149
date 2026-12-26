"""Tests for the automated technical evaluation harness (src/tech_eval.py). Read-only: no SQL Server."""

import json

from src import risk_engine, tech_eval
from src.parsers import nmap_parser

OFFICIAL = nmap_parser.NMAP_RAW_DIR / "dt149_s03_official_20261020.xml"


def test_independent_count_matches_pipeline_for_baseline():
    policy = risk_engine.load_policy()
    indep = tech_eval.independent_count(OFFICIAL, policy, use_aliases=True)
    ev = nmap_parser.parse_file(OFFICIAL)
    results, status = risk_engine.evaluate(ev.open_ports, policy)
    kpis = {r.kpi_id: r for r in results}
    assert indep["n_open"] == len(ev.open_ports) == 24
    assert indep["KPI-1"] == kpis["KPI-1"].value
    assert status == "EXCEEDED"
    assert indep["KPI-2"] == round(kpis["KPI-2"].value, 2)


def test_independent_count_without_aliases_is_literal_matching():
    indep = tech_eval.independent_count(OFFICIAL, risk_engine.load_policy(), use_aliases=False)
    assert indep["KPI-1_ports"] == [21, 23, 2121]


def test_refuses_to_run_when_protocol_changed(tmp_path, monkeypatch):
    proto = tmp_path / "protocol.json"
    proto.write_text(json.dumps({"id": "x"}), encoding="utf-8")
    lock = tmp_path / "protocol.lock"
    lock.write_text(json.dumps({"protocol_sha256": "0" * 64}), encoding="utf-8")
    monkeypatch.setattr(tech_eval, "PROTOCOL", proto)
    monkeypatch.setattr(tech_eval, "LOCK", lock)
    assert tech_eval.main(["--run", "1", "--out", str(tmp_path)]) == 2


def test_refuses_to_run_without_lock(tmp_path, monkeypatch):
    proto = tmp_path / "protocol.json"
    proto.write_text("{}", encoding="utf-8")
    monkeypatch.setattr(tech_eval, "PROTOCOL", proto)
    monkeypatch.setattr(tech_eval, "LOCK", tmp_path / "missing.lock")
    assert tech_eval.main(["--run", "1", "--out", str(tmp_path)]) == 2


def test_official_protocol_is_locked():
    lock = json.loads(tech_eval.LOCK.read_text(encoding="utf-8"))
    assert lock["protocol_sha256"] == tech_eval.sha256_file(tech_eval.PROTOCOL)
