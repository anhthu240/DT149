"""Tests for the v2 technical evaluation (src/tech_eval2.py). Read-only on data/raw; no SQL Server."""

import json
import random

from src import tech_eval2 as t

PROTO = json.loads(t.PROTOCOL.read_text(encoding="utf-8"))
ORACLE = PROTO["oracle_label_table"]


def test_gnmap_parser_reads_official_scan():
    ports = t.parse_gnmap(t.RAW / "dt149_s03_official_20261020.gnmap")
    assert len([p for p in ports if p["state"] == "open"]) == 24
    login = next(p for p in ports if p["port"] == 513)
    assert login["name"] == "login" and login["uncertain"]


def test_oracle_on_gnmap_matches_reported_kpis():
    ports = t.parse_gnmap(t.RAW / "dt149_s03_official_20261020.gnmap")
    assert t.oracle_outcome(ORACLE["1.0"], ports)["KPI-1"] == 3
    out = t.oracle_outcome(ORACLE["1.2-nmap-service-alias"], ports)
    assert (out["KPI-1"], out["KPI-2"], out["recommended"]) == (6, 91.67, "O2")
    assert t.oracle_outcome(ORACLE["1.3-bindshell-variant"], ports)["KPI-1"] == 7


def test_oracle_rules_on_edge_cases():
    ports = [
        {"ip": "10.0.0.1", "protocol": "tcp", "port": 443, "state": "open", "name": "http", "tunnel": "ssl"},
        {"ip": "10.0.0.1", "protocol": "tcp", "port": 22, "state": "open", "name": "ssh", "tunnel": None},
        {"ip": "10.0.0.1", "protocol": "tcp", "port": 22, "state": "open", "name": "ssh", "tunnel": None},
        {"ip": "10.0.0.1", "protocol": "tcp", "port": 23, "state": "closed", "name": "telnet", "tunnel": None},
    ]
    out = t.oracle_outcome(ORACLE["1.2-nmap-service-alias"], ports)
    assert (out["n_open"], out["KPI-1"], out["KPI-2"], out["status"], out["recommended"]) == (2, 0, 0.0, "WITHIN", "O1")


def test_pipeline_agrees_with_oracle_on_small_synthetic_corpus(tmp_path):
    rng = random.Random(7)
    high = {k.split("|")[0] for tbl in ORACLE.values() if isinstance(tbl, dict) for k, v in tbl.items() if v == "H"}
    for i in range(15):
        ports = t.synthetic_scan(rng, PROTO["synthetic_vocabulary"], high)
        prefix = f"test{i:03d}_"
        t.write_xml(tmp_path / f"{prefix}scan.xml", ports)
        for label in t.POLICIES:
            assert t.comparable(t.pipeline(tmp_path, prefix, label)) == t.comparable(t.oracle_outcome(ORACLE[label], ports))


def test_refuses_to_run_when_protocol_changed(tmp_path, monkeypatch):
    proto = tmp_path / "protocol.json"
    proto.write_text("{}", encoding="utf-8")
    lock = tmp_path / "protocol.lock"
    lock.write_text(json.dumps({"protocol_sha256": "0" * 64}), encoding="utf-8")
    monkeypatch.setattr(t, "PROTOCOL", proto)
    monkeypatch.setattr(t, "LOCK", lock)
    assert t.main(["--run", "1", "--seed", "1", "--out", str(tmp_path)]) == 2


def test_official_protocol_is_locked():
    assert json.loads(t.LOCK.read_text(encoding="utf-8"))["protocol_sha256"] == t.sha256_file(t.PROTOCOL)
