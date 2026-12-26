"""DT149 Board Dashboard (Streamlit).

Run from the project root:  streamlit run src/app.py
Three comparable presentation conditions (A/B/C, see src/views.py) read the
same read-only snapshot of real Nmap evidence. Nothing is written to SQL
Server from this app and no risk-treatment action is executed.
"""

from __future__ import annotations

import json
import sys
from html import escape
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import pandas as pd  # noqa: E402
import streamlit as st  # noqa: E402

from src import data_source, decision, framework, risk_engine, views  # noqa: E402

SYSTEM_PAGES = ["Kiểm tra hệ thống", "Danh mục kịch bản & bài báo"]

st.set_page_config(page_title="DT149 – Dashboard HĐQT", layout="wide")
views.inject_css()


@st.cache_data(ttl=300, show_spinner="Đang đọc dữ liệu…")
def cached_frames(source: str) -> dict:
    return data_source.load_frames(source)


def load_policy_cached() -> dict:
    path = risk_engine.POLICY_PATH
    return _policy(str(path), path.stat().st_mtime_ns)


@st.cache_data
def _policy(path: str, mtime_ns: int) -> dict:
    return risk_engine.load_policy(Path(path))


def system_page(brief: dict, state: dict, snap, policy: dict) -> None:
    st.title("Kiểm tra hệ thống")
    st.markdown("### Nguồn dữ liệu")
    st.markdown(f"- Nguồn: **{state['source']}** · đọc lúc {brief.get('loaded_at', '—')}")
    st.markdown(f"- File XML chính thức: {', '.join(state['xml_files']) or 'chưa có'}")
    if brief.get("status") != decision.READY:
        views.waiting(brief)
        return
    integ = brief["scanning"]["integrity"]
    st.markdown("### Toàn vẹn bằng chứng")
    views.html(f"<div class='dt-kv'><div class='k'>File</div><div class='v'>{escape(integ['file_name'])}</div>"
               f"<div class='k'>So với manifest</div><div class='v'>{views.integrity_badge(integ['status'])}</div>"
               f"<div class='k'>So với official_sha256.txt</div><div class='v'>{escape(integ['reference_status'])}</div>"
               f"<div class='k'>SHA-256 tính lại</div><div class='v'><code>{escape(str(integ['actual_sha256']))}</code></div></div>")
    st.markdown("### Đối chiếu SQL Server với policy hiện hành")
    cons = brief["consistency"]
    if not cons["checked"]:
        st.info(cons["note"])
    elif cons["issues"]:
        views.html('<div class="dt-note warn"><b>Phát hiện lệch.</b> ' + escape(cons["note"]) + "<ul>"
                   + "".join(f"<li>{escape(x)}</li>" for x in cons["issues"]) + "</ul></div>")
    else:
        st.success("Giá trị KPI, trạng thái rủi ro và liên kết KPI→Finding trong DB khớp với tính lại.")
    st.markdown("### Độ nhạy theo phiên bản policy (tính lại từ cùng bằng chứng)")
    rows = [{"Policy": r["policy"], "Vai trò": r["role"], r["driver_kpi"]: f"{r['value']:g}",
             "Port tính vào": ", ".join(map(str, r["ports"])),
             "Trạng thái rủi ro": decision.STATUS_VI[r["risk_status"]], "Khuyến nghị": r["recommended"] or "—"}
            for r in decision.sensitivity(snap, policy)]
    st.dataframe(pd.DataFrame(rows), width="stretch", hide_index=True)
    st.markdown("### Policy")
    errors = risk_engine.validate_policy(policy)
    st.markdown(f"- Phiên bản: `{policy['policy_version']}` · kiểm tra hợp lệ: {'đạt' if not errors else '; '.join(errors)}")
    for d in policy.get("open_decisions", []):
        st.markdown(f"- **{d['id']} ({d['status']})** {d['topic']}: {d['note']}")
    if brief["scanning"]["data_quality"]:
        st.markdown("### Chất lượng dữ liệu")
        for n in brief["scanning"]["data_quality"]:
            st.markdown(f"- {n}")
    st.markdown("### Phân quyền")
    st.markdown("Dashboard chỉ chạy truy vấn SELECT (chặn ở `src/db.py → assert_read_only`). Nên dùng một login SQL Server "
                "chỉ có quyền đọc (db_datareader) cho dashboard, tách với login dùng để ingest.")
    with st.expander("Decision Brief (JSON)"):
        st.code(views.brief_json(brief), language="json")


def catalog_page() -> None:
    st.title("Danh mục kịch bản & ánh xạ bài báo")
    cat = json.loads((PROJECT_ROOT / "config" / "scenarios.json").read_text(encoding="utf-8"))
    rows = [{"Kịch bản": f"{s['scenario_id']} – {s['title_vi']}", "Giai đoạn": s["phase"], "Vai trò HĐQT": s["board_role"],
             "Nguồn bằng chứng": s["evidence_source"],
             "Trạng thái": "Sẵn sàng" if s["evidence_status"] == "READY" else "Chờ bằng chứng"} for s in cat["scenarios"]]
    st.dataframe(pd.DataFrame(rows), width="stretch", hide_index=True)
    st.caption("Chỉ kịch bản có bằng chứng thật mới được tính KPI. Không tạo dữ liệu giả cho kịch bản chưa có bằng chứng.")
    st.markdown("### Vai trò HĐQT theo giai đoạn (Table 1, p. 3)")
    t1 = pd.DataFrame([{"Vai trò": r, **{p: framework.TABLE1[(r, p)] for p in framework.PHASES}} for r in framework.ROLES])
    st.dataframe(t1, width="stretch", hide_index=True)
    st.markdown("### Hạn chế")
    st.markdown("**Tác giả thừa nhận (p. 9):** " + " ".join(f"{c}: {t}" for c, t in framework.LIMITATIONS_PAPER))
    st.markdown("**Khoảng trống DT149 xác định:** " + " ".join(f"{c}: {t}" for c, t in framework.GAPS_DT149))


def main() -> None:
    policy = load_policy_cached()
    state = data_source.readiness()

    st.sidebar.markdown("**DT149 · Dashboard HĐQT**")
    variant = st.sidebar.radio("Mức trình bày", list(views.VARIANTS), index=2, format_func=views.VARIANTS.get)
    page = st.sidebar.radio("Trang", views.PAGES[variant] + SYSTEM_PAGES)
    sc = policy["scenario"]
    st.sidebar.caption(f"{sc['scenario_id']} · {sc['phase']} · {sc['board_role']} · policy {policy['policy_version']}")
    if st.sidebar.button("Tải lại dữ liệu"):
        cached_frames.clear()

    snap = None
    if state["db_missing"]:
        brief = decision.waiting_brief(policy, "SQL Server chưa cấu hình: " + ", ".join(state["db_missing"]))
    else:
        try:
            snap = data_source.snapshot(state["source"], cached_frames(state["source"]))
            brief = decision.build_brief(snap, policy)
        except Exception as exc:  # show the real error instead of hiding it
            st.error(f"Không đọc được dữ liệu ({state['source']}): {exc}")
            brief = decision.waiting_brief(policy, "Lỗi đọc dữ liệu.")

    if page in SYSTEM_PAGES:
        if page == SYSTEM_PAGES[0]:
            system_page(brief, state, snap, policy)
        else:
            catalog_page()
        return

    st.title(page)
    views.html(f'<div class="dt-sub">{escape(views.VARIANTS[variant])} · nguồn: {escape(state["source"])}'
               f'{" · " + escape(brief["scanning"]["evidence_file"]) if brief.get("status") == decision.READY else ""}</div>')
    if brief.get("status") == decision.READY and brief["consistency"]["issues"]:
        st.caption("Lưu ý: giá trị lưu trong SQL Server lệch với policy hiện hành; trang hiển thị giá trị tính lại. Xem “Kiểm tra hệ thống”.")
    views.render(variant, page, brief, snap)


main()
