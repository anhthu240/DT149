"""DT149 automated technical evaluation (no participants, XML evidence only).

    python -m src.tech_eval --lock          # lock experiments/tech_eval/protocol.json (once, before any run)
    python -m src.tech_eval                 # N independent runs (fresh process each) + aggregate
    python -m src.tech_eval --run K --out DIR   (internal: one run)

Every number is recomputed from data/raw/nmap at run time. Results go to
experiments/tech_eval/runs/<UTC>/ : protocol copy, run_k.json, run.log, summary.json,
summary.md, charts/*.png. Nothing is written to SQL Server. Machine processing time
is NOT human decision time.
"""

from __future__ import annotations

import argparse
import copy
import hashlib
import json
import os
import platform
import random
import re
import shutil
import statistics
import subprocess
import sys
import tempfile
import time
import tracemalloc
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
EVAL_DIR = PROJECT_ROOT / "experiments" / "tech_eval"
PROTOCOL = EVAL_DIR / "protocol.json"
LOCK = EVAL_DIR / "protocol.lock"
RUNS_DIR = EVAL_DIR / "runs"
LINK_IDS = ("L1", "L2", "L3", "L4")


def sha256_file(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


# ---------------------------------------------------------------- independent recount (no src.* code)
def independent_count(xml_path: Path, policy: dict, use_aliases: bool) -> dict:
    """Count KPI-1 / KPI-2 straight from the XML with ElementTree, following the policy text.

    Deliberately does not import the parser or the risk engine, so it checks them.
    """
    aliases = {k.lower(): v.lower() for k, v in policy.get("service_name_normalization", {}).get("aliases", {}).items()}
    high = {s.lower() for s in policy["high_risk_services"]["services"]}
    base = {s.lower() for s in policy["approved_service_baseline"]["services"]}
    seen, rows = set(), []
    for host in ET.parse(xml_path).getroot().iter("host"):
        ip = next((a.get("addr") for a in host.iter("address") if a.get("addrtype") == "ipv4"), None)
        for port in host.iter("port"):
            st = port.find("state")
            if st is None or st.get("state") != "open":
                continue
            key = (ip, port.get("protocol"), int(port.get("portid")))
            if key in seen:
                continue
            seen.add(key)
            svc = port.find("service")
            name = (svc.get("name") if svc is not None else "") or ""
            name = name.lower()
            if use_aliases:
                if svc is not None and (svc.get("tunnel") or "").lower() == "ssl" and name == "http":
                    name = "https"
                name = aliases.get(name, name)
            rows.append((key[2], name))
    hr_ports = sorted(p for p, n in rows if n in high)
    outside = [p for p, n in rows if n not in base]
    return {"n_open": len(rows), "KPI-1": float(len(hr_ports)), "KPI-1_ports": hr_ports,
            "KPI-2": round(len(outside) / len(rows) * 100, 2) if rows else None}


# ---------------------------------------------------------------- dashboard rendering (A/B/C)
def _texts(node, out: list[str]) -> None:
    import pandas as pd
    children = getattr(node, "children", None)
    if isinstance(children, dict):
        for c in children.values():
            _texts(c, out)
    v = getattr(node, "value", None)
    if isinstance(v, pd.DataFrame):
        out.append(v.to_csv(index=False))
    elif isinstance(v, str):
        out.append(v)
    for attr in ("label", "body"):
        a = getattr(node, attr, None)
        if isinstance(a, str):
            out.append(a)


def render_variants() -> dict:
    """Render every page of each variant with Streamlit AppTest; return the visible text per variant."""
    from streamlit.testing.v1 import AppTest
    from src import views
    texts = {}
    for variant in views.VARIANTS:
        at = AppTest.from_file(str(PROJECT_ROOT / "src" / "app.py"), default_timeout=120).run()
        at.sidebar.radio[0].set_value(variant).run()
        out: list[str] = []
        for page in views.PAGES[variant]:
            at.sidebar.radio[1].set_value(page).run()
            if at.exception:
                raise RuntimeError(f"{variant}/{page}: {at.exception[0].value}")
            _texts(at.main, out)
        texts[variant] = {"pages": list(views.PAGES[variant]), "text": "\n".join(out)}
    return texts


def link_presence(text: str, brief: dict) -> dict:
    """Which trace links can a reader find in the rendered content? Checked with concrete values from the brief."""
    k1 = next(k for k in brief["interpretation"]["kpis"] if k["kpi_id"] == brief["action"]["driver_kpi"])
    rec = brief["action"]["recommended"]
    sha = brief["scanning"]["sha256"]
    lines = [t["xml_line"] for t in brief["trace"] if t["kpi_id"] == k1["kpi_id"]]
    return {
        "L1": bool(re.search(rf"{rec}\b.*{re.escape(brief['interpretation']['risk_id'])}", text)),
        "L2": k1["kpi_id"] in text and k1["value_text"] in text and k1["status_vi"] in text,
        # a finding row is linked to the KPI either in the trace table (ip tcp/port) or in a table row that
        # names both the port and the KPI (column "KPI liên quan")
        "L3": all(re.search(rf"tcp/{c['port']}\b", text)
                  or any(re.search(rf",{c['port']},", ln) and k1["kpi_id"] in ln for ln in text.splitlines())
                  for c in k1["contributing"]),
        "L4": sha in text and "Dòng trong XML" in text and all(re.search(rf"\b{ln}\b", text) for ln in lines if ln),
    }


def leakage_checks(texts: dict, brief: dict) -> dict:
    k1 = next(k for k in brief["interpretation"]["kpis"] if k["kpi_id"] == "KPI-1")
    k2 = next(k for k in brief["interpretation"]["kpis"] if k["kpi_id"] == "KPI-2")
    a, b, c = (texts[v]["text"] for v in "ABC")
    rec_badge = "KHUYẾN NGHỊ"
    return {
        "A_hides_kpi": "KPI-1" not in a and "KPI-2" not in a,
        "A_hides_risk_status": k1["status_vi"] not in a,
        "A_hides_recommendation": rec_badge not in a,
        "B_hides_recommendation": rec_badge not in b,
        "B_shows_pipeline_kpi": k1["value_text"] in b and k2["value_text"] in b,
        "C_shows_pipeline_kpi": k1["value_text"] in c and k2["value_text"] in c,
        "C_shows_recommendation": rec_badge in c,
    }


# ---------------------------------------------------------------- fault injection
def fault_suite(policy: dict) -> dict:
    import pandas as pd
    from src import db, decision, evidence, risk_engine
    from src.experiment import tasks
    from src.parsers import nmap_parser

    res = {}
    base_snap = decision.snapshot_from_xml()
    xml_name = base_snap.evidence.iloc[0]["file_name"]
    with tempfile.TemporaryDirectory(prefix="dt149_fault_") as td:
        td = Path(td)

        def raw_copy() -> Path:
            d = Path(tempfile.mkdtemp(dir=td))
            for p in nmap_parser.NMAP_RAW_DIR.iterdir():
                if p.is_file():
                    shutil.copy2(p, d / p.name)
            return d

        d = raw_copy()                                            # F1 tampered byte
        t = d / xml_name
        t.write_bytes(t.read_bytes().replace(b"telnet", b"telnex", 1))
        b = decision.build_brief(decision.Snapshot(base_snap.source, base_snap.evidence, base_snap.findings, raw_dir=d), policy)
        res["F1"] = b["scanning"]["integrity"]["status"] == evidence.MISMATCH

        d = raw_copy()                                            # F2 missing file
        (d / xml_name).unlink()
        b = decision.build_brief(decision.Snapshot(base_snap.source, base_snap.evidence, base_snap.findings, raw_dir=d), policy)
        res["F2"] = b["scanning"]["integrity"]["status"] == evidence.MISSING and all(x["xml_line"] is None for x in b["trace"])

        bad = td / "broken.xml"                                   # F3 malformed XML
        bad.write_text('<?xml version="1.0"?><nmaprun><host>', encoding="utf-8")
        try:
            nmap_parser.parse_file(bad)
            res["F3"] = False
        except ValueError:
            res["F3"] = True

        p = copy.deepcopy(policy)                                 # F4 invalid policy
        p["kpis"][0]["appetite_operator"] = "~"
        res["F4"] = bool(risk_engine.validate_policy(p))

        good = decision.build_brief(base_snap, policy)            # F5 stale DB-like frames (policy 1.0 values)
        findings = base_snap.findings.copy()
        findings["finding_id"] = range(1, len(findings) + 1)
        legacy = decision.build_brief(decision.Snapshot(decision.SOURCE_SQL, base_snap.evidence, findings), policy, use_aliases=False)
        frames = {
            "evidence": base_snap.evidence, "findings": findings,
            "kpis": pd.DataFrame([{"kpi_id": k["kpi_id"], "current_value": k["value"], "status": k["status"],
                                   "policy_version": policy["policy_history"][0]["version"],
                                   "computed_from_evidence_id": legacy["scanning"]["evidence_id"]}
                                  for k in legacy["interpretation"]["kpis"]]),
            "risks": pd.DataFrame([{"risk_id": legacy["interpretation"]["risk_id"],
                                    "appetite_status": legacy["interpretation"]["appetite_status"]}]),
            "mapping": pd.DataFrame([{"kpi_id": k["kpi_id"], "finding_id": c["finding_id"], "reason": c["reason"]}
                                     for k in legacy["interpretation"]["kpis"] for c in k["contributing"]]),
            "options": pd.DataFrame([{"option_id": o["option_id"], "code": o["code"]} for o in good["action"]["options"]]),
        }
        stale = decision.build_brief(decision.snapshot_from_frames(frames), policy)
        res["F5"] = len(stale["consistency"]["issues"]) > 0 and stale["interpretation"]["kpis"][0]["value"] == good["interpretation"]["kpis"][0]["value"]

        dup = pd.concat([base_snap.findings, base_snap.findings.iloc[:3]], ignore_index=True)  # F6 duplicates
        b6 = decision.build_brief(decision.Snapshot(base_snap.source, base_snap.evidence, dup), policy)
        res["F6"] = ([k["value"] for k in b6["interpretation"]["kpis"]] == [k["value"] for k in good["interpretation"]["kpis"]]
                     and any("trùng" in n for n in b6["scanning"]["data_quality"]))

        task = tasks.load_task("S03")                             # F7 config edited after lock
        _, key = tasks.build(good, task)
        lock = tasks.lock_record(good, task, key)
        lock["locked_files_sha256"] = {**lock["locked_files_sha256"], "experiments/protocol.json": "0" * 64}
        res["F7"] = any("protocol.json" in x for x in tasks.verify_lock(lock, good, key))

        try:                                                      # F8 write through read-only guard
            db.assert_read_only("UPDATE dbo.kpis SET current_value = 0")
            res["F8"] = False
        except db.ReadOnlyViolation:
            res["F8"] = True
    return res


# ---------------------------------------------------------------- one run
def one_run(k: int, out: Path) -> int:
    from src import decision, risk_engine
    from src.parsers import nmap_parser

    log = []
    t_start = time.perf_counter()
    policy = risk_engine.load_policy()
    xml = sorted(nmap_parser.NMAP_RAW_DIR.glob(f"{nmap_parser.OFFICIAL_PREFIX}*.xml"))[-1]
    cases = [("1.0", policy, False), (policy["policy_version"], policy, True)]
    cases += [(v, risk_engine.apply_variant(policy, v), True) for v in risk_engine.variant_versions(policy)]

    policies = []
    briefs = {}
    for label, pol, alias in cases:
        tracemalloc.start()
        t0 = time.perf_counter()
        snap = decision.snapshot_from_xml()
        brief = decision.build_brief(snap, pol, use_aliases=alias)
        dt = time.perf_counter() - t0
        peak = tracemalloc.get_traced_memory()[1] / 2**20
        tracemalloc.stop()
        ref = independent_count(xml, pol, alias)
        kp = {x["kpi_id"]: x for x in brief["interpretation"]["kpis"]}
        trace1 = [t for t in brief["trace"] if t["kpi_id"] == "KPI-1"]
        lines = xml.read_text(encoding="utf-8").splitlines()
        trace_ok = [t["integrity"] == "OK" and t["xml_line"] is not None
                    and f'portid="{t["port"]}"' in lines[t["xml_line"] - 1]
                    and (t["service_name"] is None or f'name="{t["service_name"]}"' in "\n".join(lines[t["xml_line"] - 1:t["xml_line"] + 2]))
                    for t in trace1]
        row = {"policy": label, "use_aliases": alias,
               "kpi1": kp["KPI-1"]["value"], "kpi2": kp["KPI-2"]["value"],
               "kpi1_ports": sorted(c["port"] for c in kp["KPI-1"]["contributing"]),
               "ref": ref,
               "kpi_match": kp["KPI-1"]["value"] == ref["KPI-1"] and kp["KPI-2"]["value"] == ref["KPI-2"]
                            and sorted(c["port"] for c in kp["KPI-1"]["contributing"]) == ref["KPI-1_ports"],
               "risk_status": brief["interpretation"]["appetite_status"], "recommended": brief["action"]["recommended"],
               "acceptable": brief["action"]["acceptable"], "not_recommended": brief["action"]["not_recommended"],
               "trace_findings": len(trace1), "trace_ok": sum(trace_ok),
               "integrity": brief["scanning"]["integrity"]["status"],
               "digest": decision.brief_digest(brief), "build_s": round(dt, 4), "peak_mib": round(peak, 3)}
        policies.append(row)
        briefs[label] = brief
        log.append(f"run {k} policy {label}: KPI-1={row['kpi1']:g} (ref {ref['KPI-1']:g}) KPI-2={row['kpi2']} "
                   f"(ref {ref['KPI-2']}) {row['risk_status']} -> {row['recommended']} trace {row['trace_ok']}/{row['trace_findings']} "
                   f"{row['build_s']}s {row['peak_mib']}MiB")

    reported = briefs[policy["policy_version"]]
    t0 = time.perf_counter()
    texts = render_variants()
    render_s = time.perf_counter() - t0
    dashboards = {v: {"pages": len(texts[v]["pages"]), "chars": len(texts[v]["text"]),
                      "links": link_presence(texts[v]["text"], reported)} for v in texts}
    for v, d in dashboards.items():
        d["n_links"] = sum(d["links"].values())
        log.append(f"run {k} dashboard {v}: {d['pages']} pages, {d['n_links']}/4 links {d['links']}")
    leak = leakage_checks(texts, reported)
    log.append(f"run {k} leakage checks: {leak}")
    faults = fault_suite(policy)
    log.append(f"run {k} faults: {faults}")

    rec = {"run": k, "pid": os.getpid(), "started_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
           "evidence_file": xml.name, "evidence_sha256": sha256_file(xml),
           "policy_file_sha256": sha256_file(PROJECT_ROOT / "config" / "policy.json"),
           "policies": policies, "dashboards": dashboards, "leakage": leak, "faults": faults,
           "render_all_variants_s": round(render_s, 3), "total_s": round(time.perf_counter() - t_start, 3)}
    (out / f"run_{k}.json").write_text(json.dumps(rec, ensure_ascii=False, indent=2), encoding="utf-8")
    with open(out / "run.log", "a", encoding="utf-8") as fh:
        fh.write("\n".join(log) + "\n")
    return 0


# ---------------------------------------------------------------- aggregate
def bootstrap_ci(values: list[float], seed: int, n: int = 10000) -> tuple[float, float]:
    rng = random.Random(seed)
    meds = sorted(statistics.median(rng.choices(values, k=len(values))) for _ in range(n))
    return meds[int(0.025 * n)], meds[int(0.975 * n) - 1]


def aggregate(out: Path, proto: dict) -> dict:
    runs = [json.loads((out / f"run_{k}.json").read_text(encoding="utf-8")) for k in range(1, proto["runs"]["n"] + 1)]
    reported = proto["reported_policy"]
    pol_labels = [p["policy"] for p in runs[0]["policies"]]
    per_policy = {}
    for lab in pol_labels:
        rows = [next(p for p in r["policies"] if p["policy"] == lab) for r in runs]
        times = [x["build_s"] for x in rows]
        per_policy[lab] = {
            "kpi1": sorted({x["kpi1"] for x in rows}), "kpi2": sorted({x["kpi2"] for x in rows}),
            "kpi1_ports": rows[0]["kpi1_ports"], "ref_kpi1": rows[0]["ref"]["KPI-1"], "ref_kpi2": rows[0]["ref"]["KPI-2"],
            "kpi_match_runs": sum(x["kpi_match"] for x in rows),
            "risk_status": sorted({x["risk_status"] for x in rows}), "recommended": sorted({x["recommended"] for x in rows}),
            "digests": sorted({x["digest"] for x in rows}),
            "trace_ok": sum(x["trace_ok"] for x in rows), "trace_total": sum(x["trace_findings"] for x in rows),
            "build_s_median": statistics.median(times), "build_s_ci95": bootstrap_ci(times, 149),
            "build_s_min": min(times), "build_s_max": max(times),
            "peak_mib_max": max(x["peak_mib"] for x in rows),
        }
    n = len(runs)
    dash = {v: {"pages": runs[0]["dashboards"][v]["pages"],
                "links": {l: sum(r["dashboards"][v]["links"][l] for r in runs) for l in LINK_IDS},
                "n_links": sorted({r["dashboards"][v]["n_links"] for r in runs}),
                "chars": sorted({r["dashboards"][v]["chars"] for r in runs})} for v in "ABC"}
    leak = {c: sum(r["leakage"][c] for r in runs) for c in runs[0]["leakage"]}
    faults = {f: sum(r["faults"][f] for r in runs) for f in runs[0]["faults"]}
    rp = per_policy[reported]
    links_n = {v: dash[v]["n_links"][0] for v in "ABC"}
    verdicts = {
        "TH1": all(p["kpi_match_runs"] == n for p in per_policy.values()),
        "TH2": len(rp["digests"]) == 1 and len({tuple(p["risk_status"]) for p in per_policy.values()}) == 1
               and len({tuple(p["recommended"]) for p in per_policy.values()}) == 1,
        "TH3a": rp["trace_ok"] == rp["trace_total"] and rp["trace_total"] > 0,
        "TH3b": all(len(dash[v]["n_links"]) == 1 for v in "ABC") and links_n["A"] < links_n["B"] < links_n["C"] == 4,
        "TH3c": all(v == n for v in leak.values()),
        "TH4": all(v == n for v in faults.values()),
        "TH5": rp["build_s_median"] < 1.0 and rp["peak_mib_max"] < 50,
    }
    summary = {"protocol_sha256": sha256_file(PROTOCOL), "n_runs": n, "pids": [r["pid"] for r in runs],
               "evidence_file": runs[0]["evidence_file"], "evidence_sha256": sorted({r["evidence_sha256"] for r in runs}),
               "per_policy": per_policy, "dashboards": dash, "leakage": leak, "faults": faults, "verdicts": verdicts,
               "render_all_variants_s": [r["render_all_variants_s"] for r in runs],
               "environment": {"python": platform.python_version(), "platform": platform.platform(),
                               "processor": platform.processor()}}
    (out / "summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    charts(out, summary, runs, proto)
    (out / "summary.md").write_text(summary_md(summary, proto), encoding="utf-8")
    return summary


def charts(out: Path, s: dict, runs: list[dict], proto: dict) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    blue, grey = "#2563EB", "#9CA3AF"
    cdir = out / "charts"
    cdir.mkdir(exist_ok=True)
    plt.rcParams.update({"font.family": "Segoe UI", "font.size": 11, "axes.spines.top": False, "axes.spines.right": False})

    labs = list(s["per_policy"])
    rep = proto["reported_policy"]
    fig, ax = plt.subplots(figsize=(6.4, 3.4), dpi=200)
    vals = [s["per_policy"][l]["kpi1"][0] for l in labs]
    refs = [s["per_policy"][l]["ref_kpi1"] for l in labs]
    names = ["1.0 (đối chứng)", "1.2 (báo cáo)", "1.3 (độ nhạy)"][:len(labs)]
    bars = ax.bar(names, vals, color=[grey if l != rep else blue for l in labs], width=0.55)
    ax.scatter(names, refs, marker="_", s=900, color="black", zorder=3, label="Đếm độc lập từ XML")
    for b_, v in zip(bars, vals):
        ax.text(b_.get_x() + b_.get_width() / 2, v + 0.15, f"{v:g}", ha="center", fontsize=11)
    ax.axhline(0, color="black", lw=0.8)
    ax.set_ylabel("KPI-1 (số dịch vụ)")
    ax.set_title("KPI-1 theo phiên bản policy · ngưỡng chấp nhận = 0", fontsize=11, loc="left")
    ax.set_ylim(0, max(vals) + 1.5)
    ax.legend(frameon=False, fontsize=9, loc="upper left")
    fig.tight_layout()
    fig.savefig(cdir / "kpi1_policy.png")
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(6.4, 3.0), dpi=200)
    vs = ["A", "B", "C"]
    nl = [s["dashboards"][v]["n_links"][0] for v in vs]
    b_ = ax.bar([f"Dashboard {v}" for v in vs], nl, color=[grey, "#93C5FD", blue], width=0.55)
    for bb, v in zip(b_, nl):
        ax.text(bb.get_x() + bb.get_width() / 2, v + 0.08, f"{v}/4", ha="center")
    ax.set_ylim(0, 4.6)
    ax.set_ylabel("Mắt xích truy vết L1–L4")
    ax.set_title("Mắt xích truy vết có trong nội dung dashboard (đo tự động)", fontsize=11, loc="left")
    fig.tight_layout()
    fig.savefig(cdir / "trace_links_abc.png")
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(6.4, 3.0), dpi=200)
    for i, lab in enumerate(labs):
        ts = [next(p for p in r["policies"] if p["policy"] == lab)["build_s"] * 1000 for r in runs]
        ax.plot(range(1, len(ts) + 1), ts, marker="o", color=blue if lab == rep else grey,
                label=names[i], lw=1.4 if lab == rep else 1)
    ax.set_xlabel("Run")
    ax.set_ylabel("ms / lần dựng Decision Brief")
    ax.set_xticks(range(1, len(runs) + 1))
    ax.set_title("Thời gian máy xử lý (không phải thời gian ra quyết định của người)", fontsize=10, loc="left")
    ax.legend(frameon=False, fontsize=9)
    fig.tight_layout()
    fig.savefig(cdir / "build_time_runs.png")
    plt.close(fig)


def summary_md(s: dict, proto: dict) -> str:
    vi = {True: "ĐẠT", False: "KHÔNG ĐẠT"}
    n = s["n_runs"]
    L = [f"# Thực nghiệm kỹ thuật DT149 – tổng hợp {n} run", "",
         f"- Protocol `{proto['protocol_id']}` v{proto['protocol_version']} (SHA-256 `{s['protocol_sha256'][:16]}…`, khóa trước khi chạy)",
         f"- Bằng chứng: `{s['evidence_file']}` (SHA-256 `{s['evidence_sha256'][0][:16]}…`) · nguồn XML · không ghi SQL Server",
         f"- Mỗi run là một tiến trình riêng (PID {', '.join(map(str, s['pids']))})",
         f"- Môi trường: Python {s['environment']['python']} · {s['environment']['platform']}",
         "- **Không đo** Decision Time, KPI Comprehension, Traceability của người; thời gian dưới đây là thời gian máy.", "",
         "## Kết quả theo giả thuyết", "", "| Giả thuyết | Tiêu chí (khóa trước) | Kết quả |", "|---|---|---|"]
    for h in proto["hypotheses"]:
        L.append(f"| {h['id']} | {h['criterion']} ({h['threshold']}) | **{vi[s['verdicts'][h['id']]]}** |")
    L += ["", "## KPI theo phiên bản policy (pipeline so với đếm độc lập)", "",
          "| Policy | KPI-1 | Đếm độc lập | KPI-2 | Đếm độc lập | Port tính vào KPI-1 | Khớp (run) | R-S03 | Khuyến nghị | Digest |",
          "|---|---|---|---|---|---|---|---|---|---|"]
    for lab, p in s["per_policy"].items():
        L.append(f"| {lab} | {', '.join(f'{x:g}' for x in p['kpi1'])} | {p['ref_kpi1']:g} | {', '.join(map(str, p['kpi2']))} | "
                 f"{p['ref_kpi2']} | {', '.join(map(str, p['kpi1_ports']))} | {p['kpi_match_runs']}/{n} | "
                 f"{', '.join(p['risk_status'])} | {', '.join(p['recommended'])} | {len(p['digests'])} digest |")
    rp = s["per_policy"][proto["reported_policy"]]
    L += ["", f"Truy vết (policy báo cáo): {rp['trace_ok']}/{rp['trace_total']} lượt finding KPI-1 khớp dòng XML, tên dịch vụ và SHA-256.", "",
          "## Dashboard A/B/C (đo trên nội dung render, mọi trang của từng mức)", "",
          "| Mức | Số trang | L1 | L2 | L3 | L4 | Tổng mắt xích | Ký tự hiển thị |", "|---|---|---|---|---|---|---|---|"]
    for v, d in s["dashboards"].items():
        L.append(f"| {v} | {d['pages']} | " + " | ".join(f"{d['links'][l]}/{n}" for l in LINK_IDS)
                 + f" | {d['n_links'][0]}/4 | {d['chars'][0]:,} |")
    L += ["", "Kiểm tra rò rỉ giữa điều kiện (số run đạt): " + ", ".join(f"{k} {v}/{n}" for k, v in s["leakage"].items()), "",
          "## Lỗi tiêm (số run phát hiện)", "", "| Mã | Lỗi | Phát hiện |", "|---|---|---|"]
    for f, v in s["faults"].items():
        L.append(f"| {f} | {proto['faults'][f]} | {v}/{n} |")
    L += ["", "## Chi phí tính toán (thời gian máy)", "",
          "| Policy | Median (ms) | CI 95% bootstrap (ms) | Min–max (ms) | Bộ nhớ đỉnh (MiB) |", "|---|---|---|---|---|"]
    for lab, p in s["per_policy"].items():
        lo, hi = p["build_s_ci95"]
        L.append(f"| {lab} | {p['build_s_median']*1000:.1f} | {lo*1000:.1f}–{hi*1000:.1f} | "
                 f"{p['build_s_min']*1000:.1f}–{p['build_s_max']*1000:.1f} | {p['peak_mib_max']:.2f} |")
    L += ["", f"Render toàn bộ trang A/B/C bằng Streamlit AppTest mỗi run: {', '.join(f'{x:.1f}' for x in s['render_all_variants_s'])} s.", "",
          "Biểu đồ: `charts/kpi1_policy.png`, `charts/trace_links_abc.png`, `charts/build_time_runs.png`."]
    return "\n".join(L) + "\n"


# ---------------------------------------------------------------- CLI
def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--lock", action="store_true")
    ap.add_argument("--run", type=int)
    ap.add_argument("--out")
    args = ap.parse_args(argv)
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    os.environ["DT149_DATA_SOURCE"] = "xml"

    if args.lock:
        if LOCK.exists():
            print(f"[DT149] {LOCK.name} đã tồn tại; không khóa lại.")
            return 1
        LOCK.write_text(json.dumps({"protocol_sha256": sha256_file(PROTOCOL),
                                    "locked_at": datetime.now(timezone.utc).isoformat(timespec="seconds")}, indent=2),
                        encoding="utf-8")
        print(f"[DT149] Đã khóa protocol: {sha256_file(PROTOCOL)[:16]}…")
        return 0

    if not LOCK.exists() or json.loads(LOCK.read_text(encoding="utf-8"))["protocol_sha256"] != sha256_file(PROTOCOL):
        print("[DT149] Protocol chưa khóa hoặc đã bị sửa sau khi khóa. Từ chối chạy.")
        return 2

    if args.run:
        return one_run(args.run, Path(args.out))

    proto = json.loads(PROTOCOL.read_text(encoding="utf-8"))
    out = RUNS_DIR / datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    out.mkdir(parents=True)
    shutil.copy2(PROTOCOL, out / "protocol.json")
    shutil.copy2(PROJECT_ROOT / "config" / "policy.json", out / "policy.json")
    env = {**os.environ, "DT149_DATA_SOURCE": "xml", "PYTHONIOENCODING": "utf-8"}
    for k in range(1, proto["runs"]["n"] + 1):
        r = subprocess.run([sys.executable, "-m", "src.tech_eval", "--run", str(k), "--out", str(out)],
                           cwd=PROJECT_ROOT, env=env, capture_output=True, text=True, encoding="utf-8")
        with open(out / "run.log", "a", encoding="utf-8") as fh:
            fh.write(f"--- run {k} exit {r.returncode}\n")
            if r.returncode:
                fh.write(r.stdout[-4000:] + r.stderr[-4000:] + "\n")
        if r.returncode:
            print(f"[DT149] Run {k} lỗi, xem {out / 'run.log'}")
            return 1
    s = aggregate(out, proto)
    print((out / "summary.md").read_text(encoding="utf-8"))
    print(f"[DT149] Đã lưu: {out}")
    return 0 if all(s["verdicts"].values()) else 3


if __name__ == "__main__":
    sys.exit(main())
