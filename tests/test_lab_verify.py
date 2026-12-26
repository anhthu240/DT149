"""Offline tests for src/lab_verify.py (no packet is sent)."""

import json

from src import lab_verify as lv


def test_identify_rules():
    assert lv.identify(21, b"220 (vsFTPd 2.3.4)\r\n") == "ftp"
    assert lv.identify(23, b"\xff\xfd\x18\xff\xfd\x20") == "telnet"
    assert lv.identify(22, b"SSH-2.0-OpenSSH_4.7p1\r\n") == "ssh"
    assert lv.identify(25, b"220 metasploitable.localdomain ESMTP Postfix\r\n") == "smtp"
    assert lv.identify(80, b"HTTP/1.1 200 OK\r\n") == "http"
    assert lv.identify(513, b"") == "port_only:login"
    assert lv.identify(3306, b"") == "no_banner"


def test_evaluate_bounds_and_decision():
    d1 = {21, 23, 512, 34572}
    scan = {"open_ports": [21, 23, 512],
            "services": {21: {"identified_as": "ftp"}, 23: {"identified_as": "no_banner"}, 512: {"identified_as": "port_only:exec"}}}
    e = lv.evaluate(scan, d1)
    assert (e["kpi1_lower"], e["kpi1_upper"], e["status"], e["recommended"]) == (1, 2, "EXCEEDED", "O2")
    assert e["d1_fixed"] == 3 and e["d1_fixed_still_open"] == 3 and e["d1_missing_now"] == [34572]
    only_port = {"open_ports": [512], "services": {512: {"identified_as": "port_only:exec"}}}
    assert lv.evaluate(only_port, d1)["status"] == "UNCERTAIN"
    assert lv.evaluate({"open_ports": [], "services": {}}, d1)["recommended"] == "O1"


def test_refuses_target_outside_lab(tmp_path):
    assert lv.run(tmp_path / "out", 1, "8.8.8.8") == 2
    assert not (tmp_path / "out").exists()


def test_refuses_unlocked_or_changed_protocol(tmp_path, monkeypatch):
    study = tmp_path / "experiments" / "x"
    study.mkdir(parents=True)
    (study / "protocol.json").write_text("{}", encoding="utf-8")
    (study / "protocol.lock").write_text(json.dumps({"protocol_sha256": "0" * 64}), encoding="utf-8")
    monkeypatch.setattr(lv, "PROJECT_ROOT", tmp_path)
    assert lv.main(["--study", "x"]) == 2


def test_both_studies_are_locked():
    for name in ("lab_verify", "lab_verify2"):
        lv.use_study(name)
        assert json.loads(lv.LOCK.read_text(encoding="utf-8"))["protocol_sha256"] == lv.sha256_file(lv.PROTOCOL)
    lv.use_study("lab_verify")
