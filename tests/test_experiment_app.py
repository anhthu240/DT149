"""End-to-end pilot session through the experiment app (results go to tmp_path)."""

import json

from streamlit.testing.v1 import AppTest

from src import decision, risk_engine
from src.experiment import storage, tasks
from tests.conftest import ROOT

APP = str(ROOT / "src" / "experiment_app.py")


def _start(monkeypatch, tmp_path, code="P01", pilot=True):
    monkeypatch.setenv("DT149_DATA_SOURCE", "xml")
    monkeypatch.setenv(storage.ENV_RESULTS_DIR, str(tmp_path))
    at = AppTest.from_file(APP, default_timeout=60).run()
    at.text_input[0].input(code).run()
    at.checkbox[0].set_value(pilot).run()
    at.checkbox[1].set_value(True).run()
    return at


def test_official_session_refused_without_lock(monkeypatch, tmp_path, official_xml):
    monkeypatch.setattr(tasks, "KEYS_DIR", tmp_path / "no_keys")
    at = _start(monkeypatch, tmp_path, pilot=False)
    assert any("Chưa khóa đáp án" in e.value for e in at.error)
    assert at.button[0].disabled


def test_official_session_accepted_with_shipped_lock(monkeypatch, tmp_path, official_xml):
    if tasks.load_lock("S03") is None:
        import pytest
        pytest.skip("answer key not locked yet")
    at = _start(monkeypatch, tmp_path, code="P03", pilot=False)
    assert not at.error, [e.value for e in at.error]
    assert not at.button[0].disabled


def test_pilot_session_records_task(monkeypatch, tmp_path, official_xml):
    at = _start(monkeypatch, tmp_path)
    assert not at.error, [e.value for e in at.error]
    at.button[0].click().run()                       # Bắt đầu buổi
    at.button[0].click().run()                       # Bắt đầu task
    assert not at.exception
    at.sidebar.radio[0].set_value("O2")
    at.sidebar.button[0].click().run()               # Gửi quyết định
    assert not at.exception, at.exception
    brief = decision.build_brief(decision.snapshot_from_xml(), risk_engine.load_policy())
    first_value = {q["prompt"]: q["choices"][0]["value"] for q in tasks.build(brief, tasks.load_task("S03"))[0]
                   if q["type"] == "choice"}
    for _ in range(2):                               # Phần 1 rồi Phần 2: chọn phương án đầu tiên, nhập số
        for r in at.sidebar.radio:
            r.set_value(first_value[r.label])
        for t in at.sidebar.text_input:
            t.input("23")
        at.sidebar.button[0].click().run()
        assert not at.exception, at.exception
    recs = storage.load(tmp_path / "raw_results.jsonl")
    assert len(recs) == 1
    r = recs[0]
    assert r["is_pilot"] and r["participant"] == "P01" and r["chosen_option"] == "O2"
    assert r["decision_time_s"] >= 0 and storage.validate(r) == []
    assert r["condition"] in "ABC" and r["pages_visited"]
    assert "Hoàn thành" in [t.value for t in at.title]
