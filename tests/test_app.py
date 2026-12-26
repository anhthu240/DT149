"""Integration: the Streamlit app renders A/B/C from the same evidence (XML source, no DB)."""

import pytest
from streamlit.testing.v1 import AppTest

from src import views
from tests.conftest import ROOT

APP = str(ROOT / "src" / "app.py")


def run(variant, page, monkeypatch, source="xml"):
    monkeypatch.setenv("DT149_DATA_SOURCE", source)
    at = AppTest.from_file(APP, default_timeout=60).run()
    at.sidebar.radio[0].set_value(variant).run()
    at.sidebar.radio[1].set_value(page).run()
    assert not at.exception, at.exception
    return at, " ".join(m.value for m in at.markdown)


@pytest.mark.parametrize("variant", list(views.PAGES))
def test_every_page_renders(variant, monkeypatch, official_xml):
    for page in views.PAGES[variant]:
        at, _ = run(variant, page, monkeypatch)
        assert not at.error


def test_baseline_hides_board_layer(monkeypatch, official_xml):
    _, text = run("A", "Dữ liệu kỹ thuật", monkeypatch)
    assert "KHUYẾN NGHỊ" not in text and "Ngưỡng chấp nhận" not in text and "R-S03" not in text


def test_b_has_kpi_but_no_recommendation(monkeypatch, official_xml):
    _, text = run("B", "Tổng quan HĐQT", monkeypatch)
    assert "KPI-1" in text and "Ngưỡng chấp nhận" in text
    assert "KHUYẾN NGHỊ" not in text and "Khuyến nghị:" not in text


def test_c_has_recommendation_and_trace(monkeypatch, official_xml):
    _, text = run("C", "Khuyến nghị & giải thích", monkeypatch)
    assert "KHUYẾN NGHỊ" in text and "Vì sao" in text
    _, text = run("C", "Truy vết bằng chứng", monkeypatch)
    assert "L4 · Finding → Bằng chứng" in text and "SHA-256 KHỚP" in text


def test_waiting_when_sql_not_configured(monkeypatch):
    for v in ("DT149_SQL_SERVER", "DT149_SQL_DATABASE", "DT149_SQL_AUTH"):
        monkeypatch.delenv(v, raising=False)
    monkeypatch.setenv("DT149_DATA_SOURCE", "sqlserver")
    at = AppTest.from_file(APP, default_timeout=60).run()
    assert not at.exception
    assert any("Đang chờ bằng chứng" in w.value for w in at.warning)


def test_bad_source_value_is_error(monkeypatch):
    monkeypatch.setenv("DT149_DATA_SOURCE", "csv")
    at = AppTest.from_file(APP, default_timeout=60).run()
    assert at.exception
