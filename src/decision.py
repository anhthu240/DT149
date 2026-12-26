"""DT149 Decision Brief: Scanning -> Interpretation -> Action, with explanation and trace.

Input : a read-only Snapshot of the evidence/findings (from SQL Server, or
        directly from the official Nmap XML when explicitly requested) + policy.
Output: a plain dict (JSON-serialisable) that every dashboard condition and
        the experiment tool read from, so all of them show the same numbers.

KPI values are recomputed here from the findings with the current policy and
compared with what SQL Server stored (consistency check). Nothing is written
anywhere and no technical action is triggered: the Action step is advisory.
"""

from __future__ import annotations

import hashlib
import json
import math
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd

from src import evidence as ev_mod
from src import framework, risk_engine
from src.parsers import nmap_parser
from src.parsers.nmap_parser import PortRecord

SOURCE_SQL = "sqlserver"
SOURCE_XML = "xml"
READY = "READY"
WAITING = "WAITING"

KPI_VI = {"KPI-1": "Số dịch vụ phơi lộ có rủi ro cao", "KPI-2": "Tỷ lệ dịch vụ mở ngoài danh mục cho phép"}
RISK_VI = {"R-S03": "Rủi ro phơi lộ dịch vụ mạng"}
SCENARIO_VI = {"S03": "Phơi lộ dịch vụ mạng"}
OPTION_VI = {
    "O1": ("Chấp nhận và theo dõi", "Chấp nhận hiện trạng và quét lại định kỳ."),
    "O2": ("Khắc phục rủi ro", "Tắt/gỡ các dịch vụ không cần thiết và hardening hệ thống."),
    "O3": ("Giới hạn truy cập", "Giữ dịch vụ nhưng giới hạn truy cập bằng firewall/segmentation và theo dõi."),
}
STATUS_VI = {
    risk_engine.EXCEEDED: "VƯỢT NGƯỠNG",
    risk_engine.WITHIN: "TRONG NGƯỠNG",
    risk_engine.THRESHOLD_NOT_DEFINED: "CHƯA CÓ NGƯỠNG",
    risk_engine.WAITING_FOR_EVIDENCE: "ĐANG CHỜ BẰNG CHỨNG",
    risk_engine.POLICY_NOT_DEFINED: "CHƯA CÓ POLICY",
    risk_engine.UNKNOWN: "CHƯA XÁC ĐỊNH",
}
LOW_CONFIDENCE = 7  # Nmap conf < 7 or method 'table' = name guessed from the port number only


@dataclass
class Snapshot:
    source: str
    evidence: pd.DataFrame
    findings: pd.DataFrame
    stored: dict[str, pd.DataFrame] = field(default_factory=dict)   # kpis / risks / mapping / options (SQL only)
    loaded_at: str = field(default_factory=lambda: datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC"))
    raw_dir: Path = nmap_parser.NMAP_RAW_DIR

    @property
    def empty(self) -> bool:
        return self.evidence is None or self.evidence.empty or self.findings is None or self.findings.empty


def snapshot_from_frames(frames: dict[str, pd.DataFrame], source: str = SOURCE_SQL,
                         raw_dir: Path = nmap_parser.NMAP_RAW_DIR) -> Snapshot:
    stored = {k: frames[k] for k in ("kpis", "risks", "mapping", "options") if k in frames}
    return Snapshot(source, frames.get("evidence", pd.DataFrame()), frames.get("findings", pd.DataFrame()),
                    stored, raw_dir=raw_dir)


def snapshot_from_xml(raw_dir: Path = nmap_parser.NMAP_RAW_DIR, prefix: str = nmap_parser.OFFICIAL_PREFIX) -> Snapshot:
    """Build the same frames straight from the official Nmap XML (no SQL Server). Opt-in only."""
    scans = sorted(nmap_parser.parse_all(raw_dir, prefix),
                   key=lambda e: (e.scan_started_at is not None, e.scan_started_at or datetime.min.replace(tzinfo=timezone.utc)))
    ev_rows, f_rows = [], []
    for i, ev in enumerate(scans, start=1):
        ev_rows.append({"evidence_id": i, "file_name": ev.file_name, "sha256": ev.sha256,
                        "nmap_file_name": ev.nmap_file_name, "nmap_sha256": ev.nmap_sha256,
                        "scanner_version": ev.scanner_version, "scan_args": ev.scan_args,
                        "scan_started_at": ev.scan_started_at.replace(tzinfo=None) if ev.scan_started_at else None,
                        "ingested_at": None})
        for p in ev.open_ports:
            f_rows.append({"finding_id": None, "evidence_id": i, "ip_address": p.ip_address, "protocol": p.protocol,
                           "port": p.port, "state": p.state, "service_name": p.service_name, "product": p.product,
                           "version": p.version, "evidence_file": ev.file_name, "evidence_sha256": ev.sha256})
    return Snapshot(SOURCE_XML, pd.DataFrame(ev_rows), pd.DataFrame(f_rows), {}, raw_dir=raw_dir)


# ---------------------------------------------------------------- helpers

def _none(v):
    if v is None:
        return None
    try:
        if isinstance(v, float) and math.isnan(v):
            return None
        if pd.isna(v):
            return None
    except (TypeError, ValueError):
        pass
    return v


def _num(v) -> float | None:
    v = _none(v)
    return None if v is None else float(v)


def finding_key(ip: str, protocol: str, port: int) -> str:
    return f"{ip} {protocol}/{int(port)}"


def _latest_evidence(evidence: pd.DataFrame) -> dict:
    df = evidence.copy()
    df["_t"] = pd.to_datetime(df.get("scan_started_at"), errors="coerce")
    df = df.sort_values(["_t", "evidence_id"], ascending=[False, False], na_position="last")
    return {k: _none(v) for k, v in df.iloc[0].drop(labels="_t").to_dict().items()}


def fmt_value(value, unit: str) -> str:
    if value is None:
        return "—"
    v = float(value)
    return f"{v:.2f}%" if unit == "%" else f"{v:g}"


def fmt_threshold(op, threshold) -> str:
    if op is None or threshold is None:
        return "chưa có"
    return f"{op} {float(threshold):g}"


# ---------------------------------------------------------------- brief

def waiting_brief(policy: dict, reason: str) -> dict:
    return {"status": WAITING, "reason": reason, "policy_version": policy["policy_version"],
            "scenario": _scenario_block(policy)}


def _scenario_block(policy: dict) -> dict:
    sc = policy["scenario"]
    return {"scenario_id": sc["scenario_id"], "title": sc["title"],
            "title_vi": SCENARIO_VI.get(sc["scenario_id"], sc["title"]),
            "phase": sc["phase"], "phase_vi": framework.PHASE_VI.get(sc["phase"], sc["phase"]),
            "board_role": sc["board_role"], "board_role_vi": framework.ROLE_VI.get(sc["board_role"], sc["board_role"]),
            "board_question": sc["board_question"],
            "paper_role_text": framework.TABLE1.get((sc["board_role"], sc["phase"]), "")}


def build_brief(snap: Snapshot, policy: dict, use_aliases: bool = True) -> dict:
    """Pure function: same snapshot + same policy -> same brief."""
    if snap is None or snap.empty:
        return waiting_brief(policy, "Chưa có bằng chứng Nmap chính thức trong nguồn dữ liệu.")

    latest = _latest_evidence(snap.evidence)
    fdf = snap.findings[snap.findings["evidence_id"] == latest["evidence_id"]]
    if fdf.empty:
        return waiting_brief(policy, f"Evidence {latest.get('file_name')} không có finding nào ở trạng thái open.")

    file_name = str(latest["file_name"])
    integrity = ev_mod.verify(file_name, latest.get("sha256"), snap.raw_dir)
    details = ev_mod.service_details(file_name, snap.raw_dir) if integrity.status == ev_mod.OK else {}

    records: list[PortRecord] = []
    finding_ids: dict[str, object] = {}
    for _, r in fdf.iterrows():
        port = int(r["port"])
        d = details.get((r["ip_address"], r["protocol"], port), {})
        records.append(PortRecord(r["ip_address"], r["protocol"], port, r["state"], _none(r["service_name"]),
                                  _none(r["product"]), _none(r["version"]),
                                  d.get("service_method"), d.get("service_conf"), d.get("tunnel")))
        finding_ids[finding_key(r["ip_address"], r["protocol"], port)] = _none(r.get("finding_id"))
    prepared, dq_notes = risk_engine.prepare_findings(records)

    results = [risk_engine.evaluate_kpi(k, prepared, policy, use_aliases) for k in policy["kpis"]]
    risk_status = risk_engine.risk_status_of(results)
    rec = risk_engine.recommend({r.kpi_id: r.status for r in results}, policy)
    kdefs = {k["kpi_id"]: k for k in policy["kpis"]}

    # ---- Scanning (technical layer)
    findings_out = []
    for f in prepared:
        key = finding_key(f.ip_address, f.protocol, f.port)
        canonical, raw = risk_engine.normalize_service(f, policy, use_aliases)
        low_conf = (f.service_method == "table") or (f.service_conf is not None and f.service_conf < LOW_CONFIDENCE)
        findings_out.append({
            "finding_key": key, "finding_id": finding_ids.get(key), "ip_address": f.ip_address,
            "protocol": f.protocol, "port": f.port, "state": f.state, "service_name": f.service_name,
            "service_canonical": canonical or None, "product": f.product, "version": f.version,
            "service_method": f.service_method, "service_conf": f.service_conf,
            "low_confidence": bool(low_conf) if f.service_method or f.service_conf is not None else None,
            "kpis": [r.kpi_id for r in results if any(c[0] is f for c in r.contributing)],
        })
    service_counts = (pd.Series([x["service_name"] or "(không nhận diện)" for x in findings_out])
                      .value_counts().rename_axis("service").reset_index(name="count").to_dict("records"))
    scanning = {
        "evidence_file": file_name, "sha256": latest.get("sha256"), "evidence_id": latest.get("evidence_id"),
        "nmap_companion": latest.get("nmap_file_name"), "scanner_version": latest.get("scanner_version"),
        "scan_args": latest.get("scan_args"),
        "scan_started_at": str(latest.get("scan_started_at")) if latest.get("scan_started_at") is not None else None,
        "n_open": len(prepared), "n_assets": len({f.ip_address for f in prepared}),
        "findings": findings_out, "service_counts": service_counts, "data_quality": dq_notes,
        "integrity": integrity.__dict__,
    }

    # ---- Interpretation (board layer)
    kpis_out = []
    for r in results:
        k = kdefs[r.kpi_id]
        kpis_out.append({
            "kpi_id": r.kpi_id, "name": k["name"], "name_vi": KPI_VI.get(r.kpi_id, k["name"]),
            "formula": k["formula"], "unit": k["unit"], "value": r.value,
            "value_text": fmt_value(r.value, k["unit"]),
            "numerator": r.numerator, "denominator": r.denominator,
            "appetite_operator": k.get("appetite_operator"), "appetite_threshold": k.get("appetite_threshold"),
            "threshold_text": fmt_threshold(k.get("appetite_operator"), k.get("appetite_threshold")),
            "status": r.status, "status_vi": STATUS_VI.get(r.status, r.status),
            "decides_status": k.get("appetite_threshold") is not None,
            "contributing": [{"finding_key": finding_key(f.ip_address, f.protocol, f.port),
                              "finding_id": finding_ids.get(finding_key(f.ip_address, f.protocol, f.port)),
                              "port": f.port, "service_name": f.service_name, "reason": reason}
                             for f, reason in r.contributing],
        })
    risk = policy["risk"]
    interpretation = {
        "risk_id": risk["risk_id"], "risk_title": risk["title"], "risk_title_vi": RISK_VI.get(risk["risk_id"], risk["title"]),
        "risk_description": risk.get("description"), "business_impact": risk.get("business_impact"),
        "appetite_status": risk_status, "appetite_status_vi": STATUS_VI.get(risk_status, risk_status),
        "kpis": kpis_out, "asset_context": policy.get("asset_context"),
    }

    # ---- Action (advisory only)
    effects = policy.get("recommendation_rule", {}).get("expected_effect", {})
    options_out = []
    for o in policy["decision_options"]:
        code = o["code"]
        tag = ("recommended" if code == rec.recommended else "acceptable" if code in rec.acceptable
               else "not_recommended" if code in rec.not_recommended else None)
        vi_title, vi_desc = OPTION_VI.get(code, (o["title"], o.get("description", "")))
        options_out.append({"option_id": o["option_id"], "code": code, "title": o["title"], "title_vi": vi_title,
                            "description_vi": vi_desc, "board_role": o.get("board_role", policy["scenario"]["board_role"]),
                            "followup_role": o.get("followup_role"), "followup": o.get("followup"),
                            "expected_effect": effects.get(code), "tag": tag})
    action = {"recommended": rec.recommended, "acceptable": rec.acceptable, "not_recommended": rec.not_recommended,
              "driver_kpi": rec.driver_kpi, "driver_status": rec.driver_status, "reason": rec.reason,
              "options": options_out, "advisory_only": True,
              "rule_source": policy.get("recommendation_rule", {}).get("source")}

    # ---- Trace: Decision -> Risk -> KPI -> Finding -> Raw evidence (+ XML line, integrity)
    trace = []
    for r in results:
        for f, reason in r.contributing:
            key = finding_key(f.ip_address, f.protocol, f.port)
            trace.append({"risk_id": risk["risk_id"], "kpi_id": r.kpi_id, "reason": reason,
                          "finding_key": key, "finding_id": finding_ids.get(key), "ip_address": f.ip_address,
                          "protocol": f.protocol, "port": f.port, "service_name": f.service_name,
                          "product": f.product, "version": f.version,
                          "service_method": f.service_method, "service_conf": f.service_conf,
                          "evidence_file": file_name, "sha256": latest.get("sha256"),
                          "xml_line": ev_mod.locate_port(file_name, f.ip_address, f.protocol, f.port, snap.raw_dir),
                          "integrity": integrity.status})

    brief = {
        "status": READY, "source": snap.source, "loaded_at": snap.loaded_at,
        "policy_version": policy["policy_version"], "use_aliases": use_aliases,
        "scenario": _scenario_block(policy), "scanning": scanning, "interpretation": interpretation,
        "action": action, "trace": trace, "open_decisions": policy.get("open_decisions", []),
    }
    brief["explanation"] = explain(brief)
    brief["consistency"] = check_consistency(snap, brief)
    return brief


def explain(brief: dict) -> list[dict]:
    """Human-readable reasoning chain (Vietnamese) built only from the brief's own values."""
    s, i, a = brief["scanning"], brief["interpretation"], brief["action"]
    steps = [{"step": "Scanning", "text":
              f"File bằng chứng {s['evidence_file']} (SHA-256 {str(s['sha256'])[:12]}…, quét {s['scan_started_at'] or '—'} UTC) "
              f"ghi nhận {s['n_open']} dịch vụ mở trên {s['n_assets']} tài sản."}]
    for k in i["kpis"]:
        if k["value"] is None:
            steps.append({"step": "Interpretation", "text": f"{k['kpi_id']} chưa tính được ({k['status_vi']})."})
            continue
        ports = ", ".join(f"{c['service_name'] or '?'} {c['port']}" for c in k["contributing"][:8])
        more = "" if len(k["contributing"]) <= 8 else f" và {len(k['contributing']) - 8} dịch vụ khác"
        frac = f" ({k['numerator']}/{k['denominator']})" if k["unit"] == "%" else ""
        if k["decides_status"]:
            steps.append({"step": "Interpretation", "text":
                          f"{k['kpi_id']} – {k['name_vi']} = {k['value_text']}{frac}; ngưỡng chấp nhận {k['threshold_text']} "
                          f"→ {k['status_vi']}. Gồm: {ports or 'không có'}{more}."})
        else:
            steps.append({"step": "Interpretation", "text":
                          f"{k['kpi_id']} – {k['name_vi']} = {k['value_text']}{frac}; chưa có ngưỡng chấp nhận nên chỉ để tham khảo, "
                          "không quyết định trạng thái rủi ro."})
    steps.append({"step": "Interpretation", "text": f"{i['risk_id']} – {i['risk_title_vi']}: {i['appetite_status_vi']} so với mức chấp nhận rủi ro."})
    if a["recommended"]:
        steps.append({"step": "Action", "text":
                      f"Quy tắc khuyến nghị (DT149): khi {a['driver_kpi']} {STATUS_VI.get(a['driver_status'], a['driver_status'])} "
                      f"→ khuyến nghị {a['recommended']}; chấp nhận tạm thời: {', '.join(a['acceptable']) or 'không'}; "
                      f"không khuyến nghị: {', '.join(a['not_recommended']) or 'không'}. {a['reason']}"})
    else:
        steps.append({"step": "Action", "text": f"Không đưa khuyến nghị: {a['reason']}"})
    low = [f for f in s["findings"] if f.get("low_confidence")]
    if low:
        steps.append({"step": "Lưu ý", "text": "Nmap chỉ đoán tên dịch vụ theo số cổng (chưa xác minh bằng probe) ở: "
                      + ", ".join(f"{f['port']}/{f['service_name'] or '?'}" for f in low) + "."})
    if s["integrity"]["status"] != ev_mod.OK:
        steps.append({"step": "Lưu ý", "text": f"Không xác minh được tính toàn vẹn file bằng chứng ({s['integrity']['status']})."})
    return steps


def check_consistency(snap: Snapshot, brief: dict) -> dict:
    """Compare what SQL Server stored with what the evidence + current policy give now."""
    if snap.source != SOURCE_SQL or not snap.stored:
        return {"checked": False, "issues": [], "note": "Nguồn dữ liệu không phải SQL Server: không có giá trị lưu sẵn để đối chiếu."}
    issues: list[str] = []
    kp = snap.stored.get("kpis")
    latest_id = brief["scanning"]["evidence_id"]
    if kp is not None and not kp.empty:
        stored = {r["kpi_id"]: r for _, r in kp.iterrows()}
        for k in brief["interpretation"]["kpis"]:
            row = stored.get(k["kpi_id"])
            if row is None:
                issues.append(f"{k['kpi_id']} chưa có trong dbo.kpis.")
                continue
            sv = _num(row.get("current_value"))
            if (sv is None) != (k["value"] is None) or (sv is not None and abs(sv - k["value"]) > 0.005):
                issues.append(f"{k['kpi_id']}: DB lưu {fmt_value(sv, k['unit'])}, tính lại theo policy {brief['policy_version']} = {k['value_text']}.")
            if row.get("status") != k["status"]:
                issues.append(f"{k['kpi_id']}: trạng thái DB {row.get('status')} ≠ tính lại {k['status']}.")
            if _none(row.get("policy_version")) != brief["policy_version"]:
                issues.append(f"{k['kpi_id']}: DB ghi policy {row.get('policy_version')}, policy hiện hành {brief['policy_version']}.")
            if _none(row.get("computed_from_evidence_id")) is not None and int(row["computed_from_evidence_id"]) != int(latest_id):
                issues.append(f"{k['kpi_id']}: DB tính từ evidence_id {row['computed_from_evidence_id']}, evidence mới nhất là {latest_id}.")
    rk = snap.stored.get("risks")
    if rk is not None and not rk.empty:
        row = rk[rk["risk_id"] == brief["interpretation"]["risk_id"]]
        if row.empty:
            issues.append(f"{brief['interpretation']['risk_id']} chưa có trong dbo.risks.")
        elif row.iloc[0]["appetite_status"] != brief["interpretation"]["appetite_status"]:
            issues.append(f"Rủi ro: DB lưu {row.iloc[0]['appetite_status']}, tính lại {brief['interpretation']['appetite_status']}.")
    mp = snap.stored.get("mapping")
    if mp is not None:
        for k in brief["interpretation"]["kpis"]:
            want = {c["finding_id"] for c in k["contributing"] if c["finding_id"] is not None}
            have = set(int(x) for x in mp.loc[mp["kpi_id"] == k["kpi_id"], "finding_id"])
            if want != have:
                issues.append(f"{k['kpi_id']}: liên kết KPI→Finding trong DB ({len(have)}) khác tính lại ({len(want)}).")
    op = snap.stored.get("options")
    if op is not None:
        db_codes = set(op["code"]) if not op.empty else set()
        pol_codes = {o["code"] for o in brief["action"]["options"]}
        if db_codes != pol_codes:
            issues.append(f"Phương án trong DB {sorted(db_codes)} khác policy {sorted(pol_codes)}.")
    return {"checked": True, "issues": issues,
            "note": "Khớp." if not issues else "DB chưa được cập nhật theo policy/evidence hiện hành. "
                    "Dashboard hiển thị giá trị tính lại từ findings; để đồng bộ DB, người vận hành chạy "
                    "`python -m src.db init` rồi `python -m src.db ingest`."}


def brief_digest(brief: dict) -> str:
    """Stable hash of the decision-relevant content (used to lock experiment answer keys)."""
    core = {k: brief.get(k) for k in ("policy_version", "use_aliases", "scenario", "interpretation", "action")}
    core = json.loads(json.dumps(core, default=str))
    for k in (core.get("interpretation") or {}).get("kpis", []):
        for c in k.get("contributing", []):
            c.pop("finding_id", None)          # DB surrogate key: same evidence must give the same digest from XML or SQL
    core["evidence"] = {k: brief["scanning"].get(k) for k in ("evidence_file", "sha256", "n_open")} if brief.get("scanning") else None
    return hashlib.sha256(json.dumps(core, sort_keys=True, ensure_ascii=False, default=str).encode("utf-8")).hexdigest()


def decision_record_markdown(brief: dict) -> str:
    """Decision brief for the board minutes (download only; nothing is stored or executed)."""
    sc, i, a, s = brief["scenario"], brief["interpretation"], brief["action"], brief["scanning"]
    lines = [f"# Biên bản hỗ trợ quyết định – {sc['scenario_id']} {sc['title_vi']}", "",
             f"- Giai đoạn: {sc['phase']} ({sc['phase_vi']}) · Vai trò HĐQT: {sc['board_role']} ({sc['board_role_vi']})",
             f"- Câu hỏi cho HĐQT: {sc['board_question']}",
             f"- Policy: {brief['policy_version']} · Nguồn dữ liệu: {brief['source']} · Lập lúc: {brief['loaded_at']}",
             f"- Mã kiểm (digest): {brief_digest(brief)[:16]}", "", "## Diễn giải"]
    lines += [f"- {e['step']}: {e['text']}" for e in brief["explanation"]]
    lines += ["", "## Phương án", "| Mã | Phương án | Đánh giá | Hệ quả dự kiến |", "|---|---|---|---|"]
    tag_vi = {"recommended": "Khuyến nghị", "acceptable": "Chấp nhận tạm thời", "not_recommended": "Không khuyến nghị", None: "—"}
    lines += [f"| {o['code']} | {o['title_vi']} | {tag_vi[o['tag']]} | {o['expected_effect'] or '—'} |" for o in a["options"]]
    lines += ["", "## Truy vết bằng chứng (KPI quyết định)", "| KPI | Finding | Dịch vụ | File | Dòng XML | Toàn vẹn |", "|---|---|---|---|---|---|"]
    lines += [f"| {t['kpi_id']} | {t['finding_key']} | {t['service_name'] or '?'} | {t['evidence_file']} | {t['xml_line'] or '—'} | {t['integrity']} |"
              for t in brief["trace"] if t["kpi_id"] == a["driver_kpi"]]
    lines += ["", f"SHA-256 file bằng chứng: `{s['sha256']}`", "",
              "Quyết định cuối cùng thuộc về HĐQT. Hệ thống chỉ khuyến nghị, không thực thi hành động kỹ thuật nào."]
    return "\n".join(lines)


def sensitivity(snap: "Snapshot", policy: dict) -> list[dict]:
    """KPI-1 / risk / recommendation under: literal matching (as policy 1.0), the baseline, and each analysis variant.

    Values are computed from the same evidence each time; nothing here is a stored number.
    """
    from src import risk_engine as _re
    cases = [("1.0 (so khớp nguyên văn tên Nmap)", policy, False, "lịch sử"),
             (policy["policy_version"], policy, True, "BASELINE")]
    cases += [(v, _re.apply_variant(policy, v), True, "biến thể") for v in _re.variant_versions(policy)]
    rows = []
    for label, pol, alias, role in cases:
        b = build_brief(snap, pol, use_aliases=alias)
        if b.get("status") != READY:
            continue
        driver = b["action"]["driver_kpi"]
        k = next(x for x in b["interpretation"]["kpis"] if x["kpi_id"] == driver)
        rows.append({"policy": label, "role": role, "driver_kpi": driver, "value": k["value"],
                     "ports": [c["port"] for c in k["contributing"]],
                     "risk_status": b["interpretation"]["appetite_status"], "recommended": b["action"]["recommended"]})
    return rows
