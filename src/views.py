"""Dashboard presentation layers shared by the main app and the experiment app.

Three comparable conditions read the SAME Decision Brief (src/decision.py):
  A – Baseline : technical information only (evidence + open services).
  B – KPI      : A + KPI, risk, business impact, risk-appetite thresholds.
  C – Decision : B + recommendation, explanation chain and evidence trace.
Only the presentation differs, never the data.
"""

from __future__ import annotations

import json
from html import escape

import pandas as pd
import streamlit as st

from src import decision, framework

VARIANTS = {
    "A": "A – Cơ bản (thông tin kỹ thuật)",
    "B": "B – KPI, rủi ro và ngưỡng chấp nhận",
    "C": "C – KPI, khuyến nghị, giải thích và truy vết",
}
PAGES = {
    "A": ["Dữ liệu kỹ thuật"],
    "B": ["Tổng quan HĐQT", "Rủi ro & KPI", "Dữ liệu kỹ thuật"],
    "C": ["Tổng quan HĐQT", "Rủi ro & KPI", "Khuyến nghị & giải thích", "Truy vết bằng chứng", "Dữ liệu kỹ thuật"],
}
ACCENT = "#1D4ED8"

CSS = f"""
<style>
html, body, [class*="css"], .stMarkdown {{
  font-family: "Segoe UI", -apple-system, "Helvetica Neue", Roboto, Arial, sans-serif; color: #111827; }}
.block-container {{ padding-top: 1.6rem; max-width: 1180px; }}
h1 {{ font-size: 1.6rem !important; font-weight: 600 !important; color: #111827; }}
h3 {{ font-size: 1.1rem !important; font-weight: 600 !important; color: #111827; margin-top: 1.2rem !important; }}
section[data-testid="stSidebar"] {{ border-right: 1px solid #E5E7EB; }}
.dt-sub {{ color: #4B5563; font-size: 0.95rem; margin: -0.4rem 0 1rem; }}
.dt-flow {{ display: flex; flex-wrap: wrap; gap: 6px; align-items: center; margin: 0 0 1rem; font-size: 0.88rem; }}
.dt-flow .s {{ border: 1px solid #D1D5DB; padding: 3px 10px; border-radius: 3px; color: #374151; }}
.dt-flow .s.on {{ border-color: {ACCENT}; color: {ACCENT}; font-weight: 600; }}
.dt-flow .a {{ color: #9CA3AF; }}
.dt-table {{ width: 100%; border-collapse: collapse; font-size: 0.95rem; margin-bottom: 0.8rem; }}
.dt-table th {{ text-align: left; font-weight: 600; color: #4B5563; font-size: 0.8rem; text-transform: uppercase;
  letter-spacing: .03em; border-bottom: 1px solid #D1D5DB; padding: 7px 10px; }}
.dt-table td {{ border-bottom: 1px solid #F0F1F3; padding: 9px 10px; vertical-align: top; }}
.dt-big {{ font-size: 1.35rem; font-weight: 600; }}
.dt-badge {{ display: inline-block; font-size: .78rem; font-weight: 600; padding: 1px 8px; border-radius: 3px;
  border: 1px solid #D1D5DB; color: #374151; background: #fff; white-space: nowrap; }}
.dt-badge.bad {{ border-color: #B42318; color: #B42318; }}
.dt-badge.ok {{ border-color: #067647; color: #067647; }}
.dt-badge.rec {{ border-color: {ACCENT}; background: {ACCENT}; color: #fff; }}
.dt-note {{ border-left: 3px solid {ACCENT}; background: #F5F8FF; padding: 10px 14px; margin: .4rem 0 1rem; }}
.dt-note.warn {{ border-left-color: #B54708; background: #FFFAEB; }}
.dt-q {{ border-left: 3px solid {ACCENT}; padding: 8px 14px; margin: .6rem 0 1rem; font-size: 1.08rem; font-weight: 500; }}
.dt-muted {{ color: #6B7280; font-size: .88rem; }}
.dt-kv {{ display: grid; grid-template-columns: max-content 1fr; gap: 5px 18px; font-size: .95rem; margin-bottom: .8rem; }}
.dt-kv .k {{ color: #6B7280; }} .dt-kv .v {{ overflow-wrap: anywhere; }}
ol.dt-steps li {{ margin-bottom: 6px; }}
</style>
"""


def html(block: str) -> None:
    st.markdown(block, unsafe_allow_html=True)


def inject_css() -> None:
    html(CSS)


def badge(status: str) -> str:
    cls = {"EXCEEDED": "dt-badge bad", "WITHIN": "dt-badge ok"}.get(status, "dt-badge")
    return f'<span class="{cls}">{escape(decision.STATUS_VI.get(status, status))}</span>'


def integrity_badge(status: str) -> str:
    if status == "OK":
        return '<span class="dt-badge ok">SHA-256 KHỚP</span>'
    return f'<span class="dt-badge bad">{escape(status)}</span>'


def flow(active: str | None = None) -> None:
    parts = [f'<span class="s{" on" if s == active else ""}">{s} · {framework.STEP_VI[s]}</span>' for s in framework.STEPS]
    html('<div class="dt-flow">' + '<span class="a">→</span>'.join(parts) + "</div>")


def paper_note(step: str) -> None:
    t = framework.TABLE2_ROUTINE[step]
    with st.expander(f"Căn cứ bài báo (Table 2 · Routine · {step})"):
        st.markdown(f"**Key practice:** {t['practice']}")
        for q in t["inquiries"]:
            st.markdown(f"- *{q}*")
        st.caption(f"DT149 vận hành hóa: {t['dt149']}")


def scenario_header(brief: dict) -> None:
    sc = brief["scenario"]
    html(f'<div class="dt-kv"><div class="k">Kịch bản</div><div class="v"><b>{escape(sc["scenario_id"])} – {escape(sc["title_vi"])}</b></div>'
         f'<div class="k">Giai đoạn</div><div class="v">{escape(sc["phase"])} ({escape(sc["phase_vi"])})</div>'
         f'<div class="k">Vai trò HĐQT</div><div class="v">{escape(sc["board_role"])} ({escape(sc["board_role_vi"])})</div></div>'
         f'<div class="dt-q">{escape(sc["board_question"])}</div>')


def waiting(brief: dict) -> None:
    st.warning(f"Đang chờ bằng chứng LAB được phép. {brief.get('reason', '')}")


# ------------------------------------------------------------------ A: technical layer

def _without_empty_ids(df: pd.DataFrame) -> pd.DataFrame:
    """Finding ID is the SQL Server key; when reading the XML directly there is none, so hide the empty column."""
    if "Finding ID" in df.columns and df["Finding ID"].isna().all():
        return df.drop(columns="Finding ID")
    return df


def technical_page(brief: dict, snap: decision.Snapshot | None, show_kpi_columns: bool = False) -> None:
    s = brief["scanning"]
    html(f'<div class="dt-kv"><div class="k">File bằng chứng</div><div class="v"><b>{escape(s["evidence_file"])}</b></div>'
         f'<div class="k">SHA-256</div><div class="v"><code>{escape(str(s["sha256"]))}</code></div>'
         f'<div class="k">Thời điểm quét (UTC)</div><div class="v">{escape(str(s["scan_started_at"]))}</div>'
         f'<div class="k">Lệnh quét</div><div class="v"><code>{escape(str(s["scan_args"]))}</code></div>'
         f'<div class="k">Số dịch vụ mở</div><div class="v"><b>{s["n_open"]}</b> trên {s["n_assets"]} tài sản</div></div>')
    rows = []
    for f in s["findings"]:
        row = {"Finding ID": f["finding_id"], "IP": f["ip_address"], "Giao thức": f["protocol"], "Port": f["port"],
               "Dịch vụ (Nmap)": f["service_name"] or "(không nhận diện)", "Product": f["product"] or "",
               "Version": f["version"] or "",
               "Nhận diện": (f"{f['service_method']} / conf {f['service_conf']}" if f["service_method"] else "")}
        if show_kpi_columns:
            row["KPI liên quan"] = ", ".join(f["kpis"])
        rows.append(row)
    st.markdown("### Dịch vụ đang mở")
    st.dataframe(_without_empty_ids(pd.DataFrame(rows)), width="stretch", hide_index=True)
    st.caption("“table / conf 3” nghĩa là Nmap chỉ đoán tên dịch vụ theo số cổng, chưa xác minh bằng probe.")
    st.markdown("### Số dịch vụ theo tên")
    st.dataframe(pd.DataFrame(s["service_counts"]).rename(columns={"service": "Dịch vụ", "count": "Số port"}),
                 width="content", hide_index=True)
    if snap is not None and not snap.evidence.empty:
        with st.expander("Evidence Manifest"):
            cols = {"file_name": "File XML", "sha256": "SHA-256 (XML)", "nmap_file_name": "File .nmap",
                    "nmap_sha256": "SHA-256 (.nmap)", "scanner_version": "Nmap", "scan_started_at": "Quét (UTC)",
                    "ingested_at": "Ingest (UTC)"}
            have = [c for c in cols if c in snap.evidence.columns]
            st.dataframe(snap.evidence[have].rename(columns=cols), width="stretch", hide_index=True)


# ------------------------------------------------------------------ B: board layer (KPI / risk / appetite)

def kpi_table(brief: dict) -> None:
    rows = "".join(
        f"<tr><td><b>{escape(k['kpi_id'])}</b><div class='dt-muted'>{escape(k['name_vi'])}</div></td>"
        f"<td class='dt-big'>{escape(k['value_text'])}</td>"
        f"<td>{escape(k['threshold_text'])}</td><td>{badge(k['status'])}</td>"
        f"<td class='dt-muted'>{escape(k['formula'])}"
        + (f"<br>= {k['numerator']}/{k['denominator']}" if k["unit"] == "%" and k["numerator"] is not None else "")
        + "</td></tr>"
        for k in brief["interpretation"]["kpis"])
    html('<table class="dt-table"><thead><tr><th>KPI</th><th>Giá trị</th><th>Ngưỡng chấp nhận</th>'
         f'<th>Trạng thái</th><th>Công thức</th></tr></thead><tbody>{rows}</tbody></table>')
    no_thr = [k["kpi_id"] for k in brief["interpretation"]["kpis"] if not k["decides_status"]]
    if no_thr:
        st.caption(f"{', '.join(no_thr)} chưa có ngưỡng chấp nhận nên chỉ để tham khảo, không quyết định trạng thái rủi ro.")


def risk_block(brief: dict) -> None:
    i = brief["interpretation"]
    html(f'<div class="dt-note"><b>{escape(i["risk_id"])} – {escape(i["risk_title_vi"])}</b> · {badge(i["appetite_status"])}'
         f'<div style="margin-top:6px">{escape(i["business_impact"] or "Chưa xác định tác động kinh doanh.")}</div></div>')


def asset_block(brief: dict) -> None:
    ac = brief["interpretation"].get("asset_context") or {}
    if not ac:
        return
    rows = "".join(f"<tr><td>{escape(c['criterion'])}</td><td><b>{escape(c['value'])}</b></td>"
                   f"<td class='dt-muted'>{escape(c['basis'])}</td></tr>" for c in ac.get("criteria", []))
    rows += f"<tr><td>Tài sản có thể chấp nhận mất?</td><td colspan='2'>{escape(ac.get('affordable_to_lose', '—'))}</td></tr>"
    html(f'<div class="dt-muted" style="margin-bottom:4px">Tài sản: {escape(ac.get("asset_ip", ""))} · {escape(ac.get("lab_identity", ""))}. '
         f'{escape(ac.get("scenario_role", ""))}</div>'
         '<table class="dt-table"><thead><tr><th>Tiêu chí (paper p. 4)</th><th>Giá trị</th><th>Căn cứ</th></tr></thead>'
         f'<tbody>{rows}</tbody></table>')


def options_table(brief: dict, with_tags: bool) -> None:
    tag_vi = {"recommended": '<span class="dt-badge rec">KHUYẾN NGHỊ</span>',
              "acceptable": '<span class="dt-badge">CHẤP NHẬN TẠM THỜI</span>',
              "not_recommended": '<span class="dt-badge bad">KHÔNG KHUYẾN NGHỊ</span>', None: ""}
    head = "<th>Mã</th><th>Phương án</th><th>Hệ quả dự kiến</th>" + ("<th>Đánh giá</th>" if with_tags else "")
    rows = "".join(
        f"<tr><td><b>{escape(o['code'])}</b></td><td><b>{escape(o['title_vi'])}</b><div class='dt-muted'>{escape(o['description_vi'])}</div></td>"
        f"<td class='dt-muted'>{escape(o['expected_effect'] or '—')}</td>"
        + (f"<td>{tag_vi[o['tag']]}</td>" if with_tags else "") + "</tr>"
        for o in brief["action"]["options"])
    html(f'<table class="dt-table"><thead><tr>{head}</tr></thead><tbody>{rows}</tbody></table>')


def overview_page(brief: dict, variant: str) -> None:
    flow()
    scenario_header(brief)
    s, i, a = brief["scanning"], brief["interpretation"], brief["action"]
    st.markdown("### Scanning · Thu thập")
    st.markdown(f"{s['n_open']} dịch vụ mở trên {s['n_assets']} tài sản, từ bằng chứng `{s['evidence_file']}`.")
    st.markdown("### Interpretation · Diễn giải")
    risk_block(brief)
    kpi_table(brief)
    st.markdown("### Action · Hành động")
    if variant == "C" and a["recommended"]:
        o = next(x for x in a["options"] if x["code"] == a["recommended"])
        html(f'<div class="dt-note">Khuyến nghị: <b>{escape(o["code"])} – {escape(o["title_vi"])}</b> '
             f'(căn cứ {escape(a["driver_kpi"])}: {badge(a["driver_status"])}). Xem trang “Khuyến nghị & giải thích”.</div>')
    options_table(brief, with_tags=(variant == "C"))
    st.caption("Hệ thống chỉ hỗ trợ ra quyết định. Quyết định cuối cùng thuộc về HĐQT; không có hành động kỹ thuật nào được tự động thực hiện.")


def risk_page(brief: dict) -> None:
    flow("Interpretation")
    paper_note("Interpretation")
    st.markdown("### Rủi ro và tác động kinh doanh")
    risk_block(brief)
    st.markdown("### KPI so với ngưỡng chấp nhận rủi ro")
    kpi_table(brief)
    st.markdown("### Bối cảnh tài sản")
    asset_block(brief)


# ------------------------------------------------------------------ C: recommendation, explanation, trace

def recommendation_page(brief: dict) -> None:
    flow("Action")
    paper_note("Action")
    scenario_header(brief)
    a = brief["action"]
    st.markdown("### Phương án")
    options_table(brief, with_tags=True)
    st.markdown("### Vì sao có khuyến nghị này")
    html('<ol class="dt-steps">' + "".join(
        f"<li><b>{escape(e['step'])}:</b> {escape(e['text'])}</li>" for e in brief["explanation"]) + "</ol>")
    st.caption(f"Nguồn quy tắc: {a.get('rule_source') or '—'} · Policy {brief['policy_version']}")
    roles = {(o["board_role"], o.get("followup_role")) for o in a["options"]}
    for role, follow in roles:
        st.caption(f"Vai trò khi chọn phương án: {role}" + (f"; theo dõi sau quyết định: {follow}" if follow else ""))
    st.download_button("Tải biên bản hỗ trợ quyết định (.md)", decision.decision_record_markdown(brief).encode("utf-8"),
                       file_name=f"DT149_{brief['scenario']['scenario_id']}_decision_brief.md", mime="text/markdown")


def trace_page(brief: dict) -> None:
    html('<div class="dt-flow"><span class="s on">Phương án</span><span class="a">→</span><span class="s on">Rủi ro</span>'
         '<span class="a">→</span><span class="s on">KPI</span><span class="a">→</span><span class="s on">Finding</span>'
         '<span class="a">→</span><span class="s on">Bằng chứng gốc</span></div>')
    a, i = brief["action"], brief["interpretation"]
    labels = {o["option_id"]: f"{o['code']} – {o['title_vi']}" for o in a["options"]}
    default = next((k for k, o in zip(labels, a["options"]) if o["code"] == a["recommended"]), list(labels)[0])
    option_id = st.selectbox("Phương án", list(labels), index=list(labels).index(default), format_func=labels.get)
    kpi_ids = [k["kpi_id"] for k in i["kpis"]]
    kpi_id = st.radio("KPI", kpi_ids, index=kpi_ids.index(a["driver_kpi"]) if a["driver_kpi"] in kpi_ids else 0,
                      horizontal=True, format_func=lambda k: f"{k}{' (quyết định khuyến nghị)' if k == a['driver_kpi'] else ''}")
    k = next(x for x in i["kpis"] if x["kpi_id"] == kpi_id)
    s = brief["scanning"]
    integ = s["integrity"]
    html(f'<div class="dt-kv"><div class="k">L1 · Phương án → Rủi ro</div><div class="v">{escape(labels[option_id])} xử lý '
         f'<b>{escape(i["risk_id"])} – {escape(i["risk_title_vi"])}</b></div>'
         f'<div class="k">L2 · Rủi ro → KPI</div><div class="v"><b>{escape(k["kpi_id"])}</b> – {escape(k["name_vi"])} = {escape(k["value_text"])} '
         f'(ngưỡng {escape(k["threshold_text"])}) {badge(k["status"])}</div>'
         f'<div class="k">L3 · KPI → Finding</div><div class="v">{len(k["contributing"])} finding (bảng dưới)</div>'
         f'<div class="k">L4 · Finding → Bằng chứng</div><div class="v"><b>{escape(s["evidence_file"])}</b> · SHA-256 '
         f'<code>{escape(str(s["sha256"]))}</code> · kiểm tra toàn vẹn: {integrity_badge(integ["status"])}'
         f' · đối chiếu official_sha256.txt: {escape(integ["reference_status"])}</div></div>')
    rows = [{"Finding ID": t["finding_id"], "Finding": t["finding_key"], "Dịch vụ": t["service_name"] or "(không nhận diện)",
             "Dòng trong XML": t["xml_line"], "Nhận diện": f"{t['service_method'] or ''} / conf {t['service_conf'] if t['service_conf'] is not None else '—'}",
             "Lý do liên kết": t["reason"], "Product": t["product"] or "", "File bằng chứng": t["evidence_file"]}
            for t in brief["trace"] if t["kpi_id"] == kpi_id]
    if rows:
        st.dataframe(_without_empty_ids(pd.DataFrame(rows)), width="stretch", hide_index=True)
    else:
        st.info("Không có finding nào được policy gắn vào KPI này.")
    st.caption("Mọi phương án của kịch bản đều xử lý cùng một rủi ro, nên chuỗi truy vết từ rủi ro trở xuống là chung.")


# ------------------------------------------------------------------ dispatcher

def render(variant: str, page: str, brief: dict, snap: decision.Snapshot | None) -> None:
    if variant not in PAGES or page not in PAGES[variant]:
        raise ValueError(f"page {page!r} is not part of condition {variant!r}")
    if brief.get("status") != decision.READY:
        waiting(brief)
        return
    if page == "Dữ liệu kỹ thuật":
        if variant != "A":
            flow("Scanning")
        technical_page(brief, snap, show_kpi_columns=(variant == "C"))
    elif page == "Tổng quan HĐQT":
        overview_page(brief, variant)
    elif page == "Rủi ro & KPI":
        risk_page(brief)
    elif page == "Khuyến nghị & giải thích":
        recommendation_page(brief)
    elif page == "Truy vết bằng chứng":
        trace_page(brief)


def brief_json(brief: dict) -> str:
    return json.dumps(brief, ensure_ascii=False, indent=2, default=str)


