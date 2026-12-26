"""DT149 decision exercise (surrogate board members).

Run from the project root:  streamlit run src/experiment_app.py
Flow per task: hướng dẫn chung → dashboard (A/B/C theo phân nhóm) + gửi quyết định
→ câu hỏi hiểu KPI/rủi ro → câu hỏi truy vết → mức tự tin → lưu bản ghi JSONL.
Time is measured by the app (monotonic clock). Records are written only to
experiments/results/ (never to SQL Server). Official sessions require a locked
answer key that still matches the current data.
"""

from __future__ import annotations

import hashlib
import sys
import time
import uuid
from datetime import datetime, timezone
from html import escape
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import streamlit as st  # noqa: E402

from src import data_source, decision, risk_engine, views  # noqa: E402
from src.experiment import protocol as P  # noqa: E402
from src.experiment import storage, tasks  # noqa: E402

st.set_page_config(page_title="DT149 – Bài tập ra quyết định", layout="wide")
views.inject_css()


def now_iso() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="milliseconds")


def app_build() -> str:
    h = hashlib.sha256()
    for rel in ("src/decision.py", "src/views.py", "src/risk_engine.py", "src/experiment_app.py",
                "src/experiment/tasks.py", "config/policy.json", "experiments/protocol.json"):
        h.update((PROJECT_ROOT / rel).read_bytes())
    return h.hexdigest()[:16]


@st.cache_data(ttl=600, show_spinner="Đang đọc dữ liệu…")
def cached_frames(source: str) -> dict:
    return data_source.load_frames(source)


def load_context():
    policy = risk_engine.load_policy()
    proto = P.load_protocol()
    state = data_source.readiness()
    if state["db_missing"]:
        return policy, proto, state, None, decision.waiting_brief(policy, "SQL Server chưa cấu hình.")
    snap = data_source.snapshot(state["source"], cached_frames(state["source"]))
    return policy, proto, state, snap, decision.build_brief(snap, policy)


def appetite_statement(policy: dict) -> str:
    services = policy["high_risk_services"]["services"]
    alias = {v: k for k, v in policy.get("service_name_normalization", {}).get("aliases", {}).items()}
    names = ", ".join(f"{s} (Nmap ghi là '{alias[s]}')" if s in alias else s for s in services)
    k = next(k for k in policy["kpis"] if k["kpi_id"] == policy["recommendation_rule"]["driver_kpi"])
    return (f"Mức chấp nhận rủi ro HĐQT đã đặt: số dịch vụ thuộc nhóm rủi ro cao đang mở phải {k['appetite_operator']} "
            f"{k['appetite_threshold']:g}. Nhóm rủi ro cao gồm: {names}.")


def common_brief(policy: dict, proto: dict, task: dict) -> None:
    sc = policy["scenario"]
    for para in task["brief"]:
        st.markdown(para.format(time_limit_min=proto["time_limit_s"] // 60))
    views.html(f'<div class="dt-q">{escape(sc["board_question"])}</div>')
    st.markdown(appetite_statement(policy))
    st.markdown("**Các phương án:**")
    for o in policy["decision_options"]:
        title, desc = decision.OPTION_VI.get(o["code"], (o["title"], o.get("description", "")))
        st.markdown(f"- **{o['code']} – {title}:** {desc}")


def question_widget(q: dict, key: str):
    if q["type"] == "number":
        return st.text_input(q["prompt"], key=key)
    labels = {c["value"]: c["label"] for c in q["choices"]}
    return st.radio(q["prompt"], list(labels), index=None, format_func=labels.get, key=key)


def dashboard(variant: str, brief: dict, snap, log: list) -> None:
    pages = views.PAGES[variant]
    page = st.radio("Trang", pages, horizontal=True, key=f"page_{variant}") if len(pages) > 1 else pages[0]
    if not log or log[-1]["page"] != page:
        log.append({"page": page, "t": round(time.monotonic(), 3)})
    views.render(variant, page, brief, snap)


def main() -> None:
    policy, proto, state, snap, brief = load_context()
    ss = st.session_state
    ss.setdefault("stage", "setup")

    if ss.stage == "setup":
        st.title("Bài tập ra quyết định – HĐQT giả lập")
        st.caption("Phần dành cho người điều phối.")
        if brief.get("status") != decision.READY:
            views.waiting(brief)
            return
        code = st.text_input("Mã người tham gia (ví dụ P01)").strip().upper()
        pilot = st.checkbox("Buổi thử (pilot) – bản ghi sẽ bị loại khỏi phân tích")
        consent = st.checkbox("Người tham gia đã đọc mô tả, đồng ý tham gia tự nguyện và hiểu chỉ mã người tham gia được lưu")
        problems = []
        if brief["consistency"]["issues"]:
            problems.append("SQL Server lệch với policy hiện hành (xem trang Kiểm tra hệ thống của dashboard).")
        plan = None
        if code:
            try:
                plan = P.assign(code, proto)
            except P.ProtocolError as exc:
                problems.append(str(exc))
        keys = {}
        for t in (plan or []):
            try:
                _, key = tasks.build(brief, tasks.load_task(t["scenario_id"]))
                keys[t["scenario_id"]] = key
                if not pilot:
                    problems += tasks.verify_lock(tasks.load_lock(t["scenario_id"]), brief, key)
            except (ValueError, FileNotFoundError) as exc:
                problems.append(f"{t['scenario_id']}: {exc}")
        for p in problems:
            st.error(p)
        if plan and not problems:
            st.info(f"Số task: {len(plan)} · thiết kế: {proto['design']} · seed {proto['seed']}")
        if st.button("Bắt đầu buổi", disabled=not (code and consent and plan and not problems)):
            ss.update(stage="brief", code=code, pilot=pilot, plan=plan, answer_keys=keys, idx=0, run_id=str(uuid.uuid4()))
            st.rerun()
        return

    plan, idx = ss.plan, ss.idx
    if idx >= len(plan):
        st.title("Hoàn thành")
        st.success("Cảm ơn bạn đã tham gia. Bản ghi đã được lưu.")
        if st.button("Buổi mới (người điều phối)"):
            for k in list(ss.keys()):
                del ss[k]
            st.rerun()
        return
    t = plan[idx]
    task = tasks.load_task(t["scenario_id"])
    questions, _ = tasks.build(brief, task)
    st.sidebar.markdown(f"**Task {idx + 1}/{len(plan)}**")

    if ss.stage == "brief":
        st.title("Hướng dẫn")
        common_brief(policy, proto, task)
        if st.button("Bắt đầu task", type="primary"):
            ss.update(stage="decide", t0=time.monotonic(), started_at=now_iso(), pages=[])
            st.rerun()
        return

    with st.sidebar:
        views.html(f'<div class="dt-q" style="font-size:.98rem">{escape(policy["scenario"]["board_question"])}</div>')
        st.caption(appetite_statement(policy))

    if ss.stage == "decide":
        with st.sidebar.form("decision"):
            labels = {o["code"]: f"{o['code']} – {decision.OPTION_VI.get(o['code'], (o['title'],))[0]}" for o in policy["decision_options"]}
            choice = st.radio("Quyết định của bạn", list(labels), index=None, format_func=labels.get)
            rationale = st.text_area("Lý do ngắn (không bắt buộc)", max_chars=500)
            sent = st.form_submit_button("Gửi quyết định", type="primary")
        if sent and choice:
            t1 = time.monotonic()
            ss.update(stage="questions", decision_time=t1 - ss.t0, submitted_at=now_iso(), choice=choice,
                      rationale=rationale, tq=t1)
            st.rerun()
        elif sent:
            st.sidebar.warning("Hãy chọn một phương án.")
        dashboard(t["condition"], brief, snap, ss.pages)
        return

    if ss.stage == "questions":
        with st.sidebar.form("comprehension"):
            st.markdown("**Phần 1 – Hiểu tình trạng rủi ro**")
            ans = {q["id"]: question_widget(q, f"q_{q['id']}") for q in questions if q["section"] == "comprehension"}
            ok = st.form_submit_button("Tiếp tục", type="primary")
        if ok:
            if any(v in (None, "") for v in ans.values()):
                st.sidebar.warning("Hãy trả lời tất cả câu hỏi.")
            else:
                ss.update(stage="trace", answers=dict(ans), t_trace=time.monotonic())
                st.rerun()
        dashboard(t["condition"], brief, snap, ss.pages)
        return

    if ss.stage == "trace":
        with st.sidebar.form("trace"):
            st.markdown("**Phần 2 – Tìm lại căn cứ của quyết định**")
            ans = {q["id"]: question_widget(q, f"q_{q['id']}") for q in questions if q["section"] == "traceability"}
            conf = st.slider("Bạn tự tin thế nào về quyết định của mình? (1 = rất thấp, 5 = rất cao)", 1, 5, 3)
            ok = st.form_submit_button("Hoàn tất task", type="primary")
        if ok:
            if any(v in (None, "") for v in ans.values()):
                st.sidebar.warning("Hãy trả lời tất cả câu hỏi.")
            else:
                answers = {**ss.answers, **ans}
                key = ss.answer_keys[t["scenario_id"]]
                rec = {
                    "schema_version": storage.SCHEMA_VERSION, "record_id": str(uuid.uuid4()), "run_id": ss.run_id,
                    "participant": ss.code, "is_pilot": bool(ss.pilot), "condition": t["condition"],
                    "scenario_id": t["scenario_id"], "position": int(t["position"]), "design": proto["design"],
                    "seed": int(proto["seed"]), "protocol_version": proto["protocol_version"],
                    "started_at": ss.started_at, "submitted_at": ss.submitted_at, "completed_at": now_iso(),
                    "decision_time_s": round(ss.decision_time, 3),
                    "timeout": ss.decision_time > proto["time_limit_s"],
                    "chosen_option": ss.choice, "rationale": ss.rationale, "answers": answers,
                    "scores": tasks.score(answers, key, ss.choice),
                    "trace_time_s": round(time.monotonic() - ss.t_trace, 3), "confidence": int(conf),
                    "pages_visited": [{"page": p["page"], "t_rel_s": round(p["t"] - ss.t0, 3)} for p in ss.pages],
                    "policy_version": policy["policy_version"], "brief_digest": decision.brief_digest(brief),
                    "answer_key_digest": tasks.key_digest(key), "data_source": state["source"], "app_build": app_build(),
                }
                storage.append(rec)
                ss.update(stage="brief", idx=idx + 1)
                st.rerun()
        dashboard(t["condition"], brief, snap, ss.pages)


main()
