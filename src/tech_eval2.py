"""DT149 technical evaluation v2: other data, independent references, random faults, cost curve.

    python -m src.tech_eval2 --lock        # once, before the first run (refuses to re-lock)
    python -m src.tech_eval2               # 3 runs, each in a fresh process, then aggregate

Pre-registered protocol: experiments/tech_eval2/protocol.json (locked by protocol.lock).
Read-only on data/raw; synthetic files only in a temporary directory; no SQL Server, no network.
No participants: machine time is not human decision time.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import random
import re
import shutil
import statistics
import subprocess
import sys
import tempfile
import time
import tracemalloc
from datetime import datetime, timezone
from pathlib import Path
from xml.sax.saxutils import quoteattr

PROJECT_ROOT = Path(__file__).resolve().parents[1]
EVAL_DIR = PROJECT_ROOT / "experiments" / "tech_eval2"
PROTOCOL = EVAL_DIR / "protocol.json"
LOCK = EVAL_DIR / "protocol.lock"
RUNS_DIR = EVAL_DIR / "runs"
RAW = PROJECT_ROOT / "data" / "raw" / "nmap"
POLICIES = ("1.0", "1.2-nmap-service-alias", "1.3-bindshell-variant")
NO_SERVICE = "(không có thẻ service)"


def sha256_file(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


# ---------------------------------------------------------------- oracle (hand-written label table, not policy.json)
def oracle_class(table: dict, name: str | None, tunnel: str | None) -> str:
    key = f"{(name or '').lower()}|{(tunnel or '').lower()}"
    if key in table:
        return table[key]
    return table.get(f"{(name or '').lower()}|", table["*"])


def oracle_outcome(table: dict, ports: list[dict]) -> dict:
    """ports: dicts with ip, protocol, port, state, name, tunnel in file order."""
    seen, kept = set(), []
    for p in ports:
        if p["state"] != "open":
            continue
        k = (p["ip"], p["protocol"], p["port"])
        if k in seen:
            continue
        seen.add(k)
        kept.append(p)
    if not kept:
        return {"n_open": 0, "KPI-1": None, "KPI-2": None, "status": None, "recommended": None, "kpi1_ports": []}
    cls = [oracle_class(table, p["name"], p["tunnel"]) for p in kept]
    k1 = sum(c == "H" for c in cls)
    k2 = round(sum(c != "A" for c in cls) / len(kept) * 100, 2)
    return {"n_open": len(kept), "KPI-1": float(k1), "KPI-2": k2, "status": "EXCEEDED" if k1 > 0 else "WITHIN",
            "recommended": "O2" if k1 > 0 else "O1",
            "kpi1_ports": sorted((p["ip"], p["port"]) for p, c in zip(kept, cls) if c == "H")}


# ---------------------------------------------------------------- pipeline wrapper
def policy_for(label: str):
    from src import risk_engine
    base = risk_engine.load_policy()
    if label == "1.0":
        return base, False
    if label == base["policy_version"]:
        return base, True
    return risk_engine.apply_variant(base, label), True


def pipeline(raw_dir: Path, prefix: str, label: str) -> dict:
    from src import decision
    pol, alias = policy_for(label)
    brief = decision.build_brief(decision.snapshot_from_xml(raw_dir, prefix), pol, use_aliases=alias)
    if "interpretation" not in brief:
        return {"n_open": 0, "KPI-1": None, "KPI-2": None, "status": None, "recommended": None, "kpi1_ports": [], "brief": brief}
    kp = {k["kpi_id"]: k for k in brief["interpretation"]["kpis"]}
    ip_of = {f["finding_key"]: f["ip_address"] for f in brief["scanning"]["findings"]}
    k1_ports = sorted((ip_of.get(c.get("finding_key"), c.get("ip_address")), c["port"]) for c in kp["KPI-1"]["contributing"])
    return {"n_open": brief["scanning"]["n_open"], "KPI-1": kp["KPI-1"]["value"], "KPI-2": kp["KPI-2"]["value"],
            "status": brief["interpretation"]["appetite_status"], "recommended": brief["action"]["recommended"],
            "kpi1_ports": k1_ports, "brief": brief}


def comparable(o: dict) -> dict:
    return {k: (o[k] if k != "kpi1_ports" else [list(x) for x in o[k]]) for k in
            ("n_open", "KPI-1", "KPI-2", "status", "recommended", "kpi1_ports")}


# ---------------------------------------------------------------- E1: two real LAB scans vs .gnmap
GNMAP_PORT = re.compile(r"(\d+)/([a-z|]+)/(tcp|udp)/[^/]*/([^/]*)/[^/]*/[^/]*/")


def parse_gnmap(path: Path) -> list[dict]:
    """Independent of src.parsers: reads Nmap's grepable output (another file Nmap wrote in the same scan)."""
    out = []
    for line in path.read_text(encoding="utf-8").splitlines():
        m = re.match(r"Host: (\S+) .*\tPorts: (.*?)(\tIgnored State:.*)?$", line)
        if not m:
            continue
        ip = m.group(1)
        for port, state, proto, svc in GNMAP_PORT.findall(m.group(2) + ","):
            uncertain = svc.endswith("?")
            svc = svc.rstrip("?")
            tunnel, name = (svc.split("|", 1) if "|" in svc else ("", svc))
            out.append({"ip": ip, "protocol": proto, "port": int(port), "state": state, "name": name or None,
                        "tunnel": tunnel or None, "uncertain": uncertain})
    return out


def e1_real_scans(oracle: dict) -> dict:
    from src.parsers import nmap_parser
    res = {}
    for ds, (xml_name, gn_name) in {"D1": ("dt149_s03_official_20261020.xml", "dt149_s03_official_20261020.gnmap"),
                                    "D2": ("dt149_nmap_initial.xml", "dt149_nmap_initial.gnmap")}.items():
        ev = nmap_parser.parse_file(RAW / xml_name)
        xml_set = sorted((p.ip_address, p.port, (p.service_name or "")) for p in ev.open_ports)
        gn = parse_gnmap(RAW / gn_name)
        gn_set = sorted((p["ip"], p["port"], p["name"] or "") for p in gn if p["state"] == "open")
        prefix = xml_name[:-4]
        per_policy = {}
        for label in POLICIES:
            got = pipeline(RAW, prefix, label)
            ref = oracle_outcome(oracle[label], gn)
            per_policy[label] = {"pipeline": comparable(got), "gnmap_oracle": comparable(ref),
                                 "match": comparable(got) == comparable(ref)}
        b = pipeline(RAW, prefix, "1.2-nmap-service-alias")["brief"]
        low = [f for f in b["scanning"]["findings"] if f["low_confidence"] and "KPI-1" in f["kpis"]]
        res[ds] = {"xml": xml_name, "xml_sha256": ev.sha256, "gnmap_sha256": sha256_file(RAW / gn_name),
                   "n_open_xml": len(xml_set), "n_open_gnmap": len(gn_set), "port_service_match": xml_set == gn_set,
                   "only_in_xml": [x for x in xml_set if x not in gn_set], "only_in_gnmap": [x for x in gn_set if x not in xml_set],
                   "gnmap_uncertain": [(p["port"], p["name"]) for p in gn if p["uncertain"]],
                   "integrity": b["scanning"]["integrity"]["status"],
                   "reference_status": b["scanning"]["integrity"]["reference_status"],
                   "kpi1_low_confidence": [{"port": f["port"], "service": f["service_name"], "method": f["service_method"],
                                            "conf": f["service_conf"]} for f in low],
                   "kpi1_without_low_confidence": per_policy["1.2-nmap-service-alias"]["pipeline"]["KPI-1"] - len(low),
                   "policies": per_policy}
    return res


# ---------------------------------------------------------------- E2: synthetic corpus with hand-labelled answers
def synthetic_scan(rng: random.Random, vocab: list[str], high_names: set[str], n_hosts=None, n_ports=None) -> list[dict]:
    clean = rng.random() < 0.25
    words = [w for w in vocab if not (clean and w in high_names)]
    hosts = n_hosts or rng.choice([1, 1, 1, 2])
    ports = []
    for h in range(hosts):
        ip = f"10.149.{rng.randint(0, 9)}.{10 + h}"
        k = n_ports if n_ports is not None else rng.randint(0, 40)
        for portid in rng.sample(range(1, 65536), k):
            w = rng.choice(words)
            name = None if w == NO_SERVICE else w
            tunnel = "ssl" if name == "http" and rng.random() < 0.3 else None
            state = "open" if n_ports is not None else rng.choices(["open", "closed", "filtered"], [0.85, 0.1, 0.05])[0]
            ports.append({"ip": ip, "protocol": "tcp", "port": portid, "state": state, "name": name, "tunnel": tunnel})
        if n_ports is None and ports and rng.random() < 0.2:
            ports.append(dict(rng.choice(ports)))                      # exact duplicate record
    return ports


def write_xml(path: Path, ports: list[dict], start: int = 1792468456) -> None:
    by_ip: dict[str, list[dict]] = {}
    for p in ports:
        by_ip.setdefault(p["ip"], []).append(p)
    out = ['<?xml version="1.0" encoding="UTF-8"?>',
           f'<nmaprun scanner="nmap" args="SYNTHETIC DT149-TECH-EVAL-2 (not a real scan)" start="{start}" version="7.99" xmloutputversion="1.05">']
    for ip, ps in by_ip.items():
        out.append(f'<host><status state="up"/><address addr="{ip}" addrtype="ipv4"/><ports>')
        for p in ps:
            svc = ""
            if p["name"] is not None:
                tun = f' tunnel="{p["tunnel"]}"' if p["tunnel"] else ""
                svc = f'<service name={quoteattr(p["name"])}{tun} method="probed" conf="10"/>'
            out.append(f'<port protocol="{p["protocol"]}" portid="{p["port"]}"><state state="{p["state"]}"/>{svc}</port>')
        out.append("</ports></host>")
    out.append("</nmaprun>")
    path.write_text("\n".join(out) + "\n", encoding="utf-8")


def e2_synthetic(seed: int, proto: dict, out: Path) -> dict:
    rng = random.Random(seed)
    oracle = proto["oracle_label_table"]
    vocab = proto["synthetic_vocabulary"]
    high = {k.split("|")[0] for t in POLICIES for k, v in oracle[t].items() if v == "H"}
    n = proto["datasets"]["D3"]["n_scans_per_run"]
    rows, mismatches = [], []
    with tempfile.TemporaryDirectory(prefix="dt149_syn_") as td:
        td = Path(td)
        for i in range(n):
            ports = synthetic_scan(rng, vocab, high)
            prefix = f"syn{seed}_{i:04d}_"
            xml = td / f"{prefix}scan.xml"
            write_xml(xml, ports)
            row = {"i": i, "n_records": len(ports), "xml_sha256": sha256_file(xml), "ports": ports, "policies": {}}
            for label in POLICIES:
                got, ref = comparable(pipeline(td, prefix, label)), comparable(oracle_outcome(oracle[label], ports))
                row["policies"][label] = {"pipeline": got, "oracle": ref, "match": got == ref}
                if got != ref:
                    mismatches.append({"i": i, "policy": label, "pipeline": got, "oracle": ref})
            rows.append(row)
    with open(out / f"run_seed{seed}_synthetic.jsonl", "w", encoding="utf-8") as fh:
        for r in rows:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")
    agree = {label: sum(r["policies"][label]["match"] for r in rows) for label in POLICIES}
    dec = lambda r, l: (r["policies"][l]["oracle"]["status"], r["policies"][l]["oracle"]["recommended"])
    return {"n": n, "agree": agree, "mismatches": mismatches[:20], "n_mismatches": len(mismatches),
            "status_counts": {l: {str(s): sum(r["policies"][l]["oracle"]["status"] == s for r in rows)
                                  for s in ("EXCEEDED", "WITHIN", None)} for l in POLICIES},
            "decision_differs_1.0_vs_1.2": sum(dec(r, "1.0") != dec(r, "1.2-nmap-service-alias") for r in rows),
            "decision_differs_1.2_vs_1.3": sum(dec(r, "1.2-nmap-service-alias") != dec(r, "1.3-bindshell-variant") for r in rows),
            "records_closed_or_filtered": sum(p["state"] != "open" for r in rows for p in r["ports"]),
            "records_duplicate": sum(len(r["ports"]) - len({(p["ip"], p["protocol"], p["port"]) for p in r["ports"]}) for r in rows),
            "records_ssl_http": sum(p["tunnel"] == "ssl" for r in rows for p in r["ports"]),
            "records_no_service": sum(p["name"] is None for r in rows for p in r["ports"])}


# ---------------------------------------------------------------- E3: random corruption of a copy of D1
def e3_corruption(seed: int) -> dict:
    from src import decision, evidence
    from src.parsers import nmap_parser
    rng = random.Random(seed * 7 + 1)
    name = "dt149_s03_official_20261020.xml"
    prefix = name[:-4]
    original = (RAW / name).read_bytes()
    base_snap = decision.snapshot_from_xml(RAW, prefix)
    pol, _ = policy_for("1.2-nmap-service-alias")
    base_kpis = [k["value"] for k in decision.build_brief(base_snap, pol)["interpretation"]["kpis"]]
    res = {"flip": {"n": 200, "detected_stored_sha": 0, "detected_reference": 0, "parse_error": 0,
                    "would_change_kpi_if_unchecked": 0, "undetected": []},
           "truncate": {"n": 100, "detected_stored_sha": 0, "detected_reference": 0, "parse_error": 0, "undetected": []}}
    with tempfile.TemporaryDirectory(prefix="dt149_corrupt_") as td:
        td = Path(td)
        shutil.copy2(RAW / "official_sha256.txt", td / "official_sha256.txt")
        for kind in ("flip", "truncate"):
            for t in range(res[kind]["n"]):
                data = bytearray(original)
                if kind == "flip":
                    pos = rng.randrange(len(data))
                    data[pos] = (data[pos] + rng.randint(1, 255)) % 256
                else:
                    pos = rng.randrange(1, len(data))
                    data = data[:pos]
                (td / name).write_bytes(bytes(data))
                # (a) file changed after ingestion: stored SHA comes from the original evidence record
                stored = decision.build_brief(decision.Snapshot(base_snap.source, base_snap.evidence, base_snap.findings, raw_dir=td), pol)
                a = stored["scanning"]["integrity"]["status"] != evidence.OK
                # (b) fresh parse of the changed file, checked against official_sha256.txt
                try:
                    fresh = decision.build_brief(decision.snapshot_from_xml(td, prefix), pol)
                    b = fresh["scanning"]["integrity"]["reference_status"] != evidence.OK if "scanning" in fresh else True
                    if kind == "flip" and "interpretation" in fresh and [k["value"] for k in fresh["interpretation"]["kpis"]] != base_kpis:
                        res[kind]["would_change_kpi_if_unchecked"] += 1
                except ValueError:
                    b = True
                    res[kind]["parse_error"] += 1
                res[kind]["detected_stored_sha"] += a
                res[kind]["detected_reference"] += b
                if not (a and b):
                    res[kind]["undetected"].append({"trial": t, "pos": pos, "stored": a, "reference": b})
    return res


# ---------------------------------------------------------------- E4: cost vs size
def e4_scaling(proto: dict) -> list[dict]:
    from src import decision
    rng = random.Random(149)
    vocab = proto["synthetic_vocabulary"]
    pol, alias = policy_for("1.2-nmap-service-alias")
    rows = []
    with tempfile.TemporaryDirectory(prefix="dt149_scale_") as td:
        td = Path(td)
        for size in proto["datasets"]["D4"]["sizes_open_ports"]:
            ports = synthetic_scan(rng, vocab, set(), n_hosts=1, n_ports=size)
            prefix = f"scale{size}_"
            write_xml(td / f"{prefix}scan.xml", ports)
            times = []
            for _ in range(proto["datasets"]["D4"]["repeats"]):
                t0 = time.perf_counter()
                decision.build_brief(decision.snapshot_from_xml(td, prefix), pol, use_aliases=alias)
                times.append(time.perf_counter() - t0)
            tracemalloc.start()
            decision.build_brief(decision.snapshot_from_xml(td, prefix), pol, use_aliases=alias)
            peak = tracemalloc.get_traced_memory()[1] / 2**20
            tracemalloc.stop()
            rows.append({"open_ports": size, "median_s": round(statistics.median(times), 4), "min_s": round(min(times), 4),
                         "max_s": round(max(times), 4), "peak_mib": round(peak, 2)})
    return rows


# ---------------------------------------------------------------- one run / aggregate
def one_run(k: int, seed: int, out: Path) -> int:
    proto = json.loads(PROTOCOL.read_text(encoding="utf-8"))
    t0 = time.perf_counter()
    rec = {"run": k, "seed": seed, "pid": os.getpid(), "started_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
           "policy_file_sha256": sha256_file(PROJECT_ROOT / "config" / "policy.json"),
           "E1": e1_real_scans(proto["oracle_label_table"]), "E2": e2_synthetic(seed, proto, out),
           "E3": e3_corruption(seed), "E4": e4_scaling(proto)}
    rec["total_s"] = round(time.perf_counter() - t0, 2)
    (out / f"run_{k}.json").write_text(json.dumps(rec, ensure_ascii=False, indent=2), encoding="utf-8")
    e1, e2, e3 = rec["E1"], rec["E2"], rec["E3"]
    lines = [f"run {k} seed {seed} pid {rec['pid']} total {rec['total_s']}s"]
    for ds, d in e1.items():
        lines.append(f"run {k} E1 {ds}: xml {d['n_open_xml']} / gnmap {d['n_open_gnmap']} open, port+service match {d['port_service_match']}, "
                     + ", ".join(f"{l} KPI-1 {v['pipeline']['KPI-1']:g} KPI-2 {v['pipeline']['KPI-2']} {v['pipeline']['recommended']} match {v['match']}"
                                 for l, v in d["policies"].items()))
    lines.append(f"run {k} E2: agree {e2['agree']} of {e2['n']}, mismatches {e2['n_mismatches']}, status {e2['status_counts']}")
    lines.append(f"run {k} E3: flip {e3['flip']['detected_stored_sha']}/{e3['flip']['detected_reference']} of {e3['flip']['n']} "
                 f"(KPI would change {e3['flip']['would_change_kpi_if_unchecked']}), truncate {e3['truncate']['detected_stored_sha']}/"
                 f"{e3['truncate']['detected_reference']} of {e3['truncate']['n']}")
    lines.append(f"run {k} E4: " + "; ".join(f"{r['open_ports']} ports {r['median_s']}s {r['peak_mib']}MiB" for r in rec["E4"]))
    with open(out / "run.log", "a", encoding="utf-8") as fh:
        fh.write("\n".join(lines) + "\n")
    return 0


def aggregate(out: Path, proto: dict) -> dict:
    runs = [json.loads((out / f"run_{k}.json").read_text(encoding="utf-8")) for k in range(1, proto["runs"]["n"] + 1)]
    n2 = proto["datasets"]["D3"]["n_scans_per_run"]
    e1_same = all(json.dumps(r["E1"], sort_keys=True) == json.dumps(runs[0]["E1"], sort_keys=True) for r in runs)
    th6 = e1_same and all(d["port_service_match"] and all(v["match"] for v in d["policies"].values()) for d in runs[0]["E1"].values())
    th7 = all(r["E2"]["agree"][l] == n2 for r in runs for l in POLICIES)
    th8 = all(r["E3"][k]["detected_stored_sha"] == r["E3"][k]["n"] and r["E3"][k]["detected_reference"] == r["E3"][k]["n"]
              for r in runs for k in ("flip", "truncate"))
    sizes = proto["datasets"]["D4"]["sizes_open_ports"]
    scale = [{"open_ports": s, "median_s_by_run": [next(x["median_s"] for x in r["E4"] if x["open_ports"] == s) for r in runs],
              "peak_mib_max": max(next(x["peak_mib"] for x in r["E4"] if x["open_ports"] == s) for r in runs)} for s in sizes]
    m1000 = statistics.median(next(x for x in scale if x["open_ports"] == 1000)["median_s_by_run"])
    th9 = m1000 < 1.0
    s = {"protocol_sha256": json.loads(LOCK.read_text(encoding="utf-8"))["protocol_sha256"], "n_runs": len(runs),
         "seeds": [r["seed"] for r in runs], "pids": [r["pid"] for r in runs], "E1": runs[0]["E1"], "E1_identical_across_runs": e1_same,
         "E2": [{k: r["E2"][k] for k in r["E2"] if k != "mismatches"} | {"mismatches": r["E2"]["mismatches"]} for r in runs],
         "E3": [r["E3"] for r in runs], "E4": scale, "E4_median_1000_s": round(m1000, 4),
         "verdicts": {"TH6": th6, "TH7": th7, "TH8": th8, "TH9": th9},
         "environment": {"python": sys.version.split()[0], "platform": __import__("platform").platform()}}
    (out / "summary.json").write_text(json.dumps(s, ensure_ascii=False, indent=2), encoding="utf-8")
    charts(out, s)
    (out / "summary.md").write_text(summary_md(s, proto), encoding="utf-8")
    return s


def charts(out: Path, s: dict) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.rcParams.update({"font.family": "Segoe UI", "font.size": 10, "axes.spines.top": False, "axes.spines.right": False})
    (out / "charts").mkdir(exist_ok=True)
    x = [r["open_ports"] for r in s["E4"]]
    y = [statistics.median(r["median_s_by_run"]) * 1000 for r in s["E4"]]
    fig, ax = plt.subplots(figsize=(6, 3.6), dpi=200)
    ax.plot(x, y, marker="o", color="#2563EB")
    for a, b in zip(x, y):
        ax.annotate(f"{b:.0f} ms", (a, b), textcoords="offset points", xytext=(4, 6), fontsize=8)
    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_xlabel("Số port mở trong file (dữ liệu tổng hợp)")
    ax.set_ylabel("Median thời gian dựng brief (ms)")
    ax.set_title("Chi phí theo kích thước dữ liệu, policy 1.2 (thời gian máy)", loc="left", fontsize=10)
    fig.tight_layout()
    fig.savefig(out / "charts" / "scaling.png")
    plt.close(fig)


def summary_md(s: dict, proto: dict) -> str:
    L = [f"# Thực nghiệm kỹ thuật v2 DT149 – tổng hợp {s['n_runs']} run", "",
         f"- Protocol `{proto['protocol_id']}` v{proto['protocol_version']} (SHA-256 `{s['protocol_sha256'][:16]}…`, khóa trước khi chạy)",
         f"- Seed: {s['seeds']} · PID: {s['pids']} · Python {s['environment']['python']} · {s['environment']['platform']}",
         "- **Không có người tham gia.** Không đo Decision Time, KPI Comprehension, Traceability của người. Thời gian dưới đây là thời gian máy.",
         "- D3 và D4 là dữ liệu **tổng hợp**, không phải dữ liệu LAB.", "",
         "## Kết quả theo giả thuyết", "", "| Giả thuyết | Tiêu chí (khóa trước) | Kết quả |", "|---|---|---|"]
    for h in proto["hypotheses"]:
        L.append(f"| {h['id']} | {h['criterion']} ({h['threshold']}) | **{'ĐẠT' if s['verdicts'][h['id']] else 'KHÔNG ĐẠT'}** |")
    L += ["", "## E1 – Hai lần quét LAB thật, đối chiếu với file .gnmap", "",
          "| Dữ liệu | Port mở XML / .gnmap | Port + dịch vụ khớp | Policy | KPI-1 | KPI-2 | Khuyến nghị | Khớp .gnmap |", "|---|---|---|---|---|---|---|---|"]
    for ds, d in s["E1"].items():
        for l, v in d["policies"].items():
            p = v["pipeline"]
            L.append(f"| {ds} `{d['xml']}` | {d['n_open_xml']} / {d['n_open_gnmap']} | {'có' if d['port_service_match'] else 'KHÔNG'} | {l.split('-')[0]} | "
                     f"{p['KPI-1']:g} | {p['KPI-2']} | {p['recommended']} | {'có' if v['match'] else 'KHÔNG'} |")
    for ds, d in s["E1"].items():
        L.append(f"\n{ds}: .gnmap đánh dấu nhận diện không chắc (`?`): {d['gnmap_uncertain'] or 'không có'}. "
                 f"Finding KPI-1 có độ tin cậy thấp (method=table hoặc conf < 7): "
                 f"{', '.join(f'{x['port']}/{x['service']} ({x['method']}, conf {x['conf']})' for x in d['kpi1_low_confidence']) or 'không có'}; "
                 f"KPI-1 (1.2) nếu loại chúng: {d['kpi1_without_low_confidence']:g}. Giống nhau ở mọi run: {'có' if s['E1_identical_across_runs'] else 'KHÔNG'}.")
    L += ["", "## E2 – Dữ liệu tổng hợp có đáp án dựng sẵn (bảng nhãn viết tay)", "",
          "| Seed | Số scan | Khớp 1.0 | Khớp 1.2 | Khớp 1.3 | EXCEEDED / WITHIN / không có port mở (1.2) | Quyết định 1.0 ≠ 1.2 | 1.2 ≠ 1.3 | closed/filtered | trùng | http+ssl | không có thẻ service |",
          "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for seed, e in zip(s["seeds"], s["E2"]):
        a, sc = e["agree"], e["status_counts"]["1.2-nmap-service-alias"]
        L.append(f"| {seed} | {e['n']} | {a['1.0']} | {a['1.2-nmap-service-alias']} | {a['1.3-bindshell-variant']} | "
                 f"{sc['EXCEEDED']} / {sc['WITHIN']} / {sc['None']} | {e['decision_differs_1.0_vs_1.2']} | {e['decision_differs_1.2_vs_1.3']} | "
                 f"{e['records_closed_or_filtered']} | {e['records_duplicate']} | {e['records_ssl_http']} | {e['records_no_service']} |")
    L += ["", "## E3 – Sửa ngẫu nhiên bản sao file D1", "",
          "| Seed | Sửa 1 byte: phát hiện (SHA lưu / SHA tham chiếu) | Parser báo lỗi | KPI sẽ đổi nếu không kiểm SHA | Cắt cụt: phát hiện (SHA lưu / tham chiếu) | Parser báo lỗi |",
          "|---|---|---|---|---|---|"]
    for seed, e in zip(s["seeds"], s["E3"]):
        f, t = e["flip"], e["truncate"]
        L.append(f"| {seed} | {f['detected_stored_sha']}/{f['n']} · {f['detected_reference']}/{f['n']} | {f['parse_error']} | {f['would_change_kpi_if_unchecked']} | "
                 f"{t['detected_stored_sha']}/{t['n']} · {t['detected_reference']}/{t['n']} | {t['parse_error']} |")
    L += ["", "## E4 – Chi phí theo số port mở (policy 1.2, dữ liệu tổng hợp)", "",
          "| Port mở | Median theo run (ms) | Bộ nhớ đỉnh (MiB) |", "|---|---|---|"]
    for r in s["E4"]:
        L.append(f"| {r['open_ports']} | {', '.join(f'{x * 1000:.1f}' for x in r['median_s_by_run'])} | {r['peak_mib_max']} |")
    L += ["", "Biểu đồ: `charts/scaling.png`. Dữ liệu thô: `run_k.json`, `run_seed*_synthetic.jsonl` (đủ để dựng lại từng file XML tổng hợp)."]
    return "\n".join(L) + "\n"


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--lock", action="store_true")
    ap.add_argument("--run", type=int)
    ap.add_argument("--seed", type=int)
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
                                    "locked_at": datetime.now(timezone.utc).isoformat(timespec="seconds")}, indent=2), encoding="utf-8")
        print(f"[DT149] Đã khóa protocol: {sha256_file(PROTOCOL)[:16]}…")
        return 0
    if not LOCK.exists() or json.loads(LOCK.read_text(encoding="utf-8"))["protocol_sha256"] != sha256_file(PROTOCOL):
        print("[DT149] Protocol chưa khóa hoặc đã bị sửa sau khi khóa. Từ chối chạy.")
        return 2
    if args.run:
        return one_run(args.run, args.seed, Path(args.out))
    proto = json.loads(PROTOCOL.read_text(encoding="utf-8"))
    out = Path(args.out) if args.out else RUNS_DIR / datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    out.mkdir(parents=True)
    shutil.copy2(PROTOCOL, out / "protocol.json")
    shutil.copy2(PROJECT_ROOT / "config" / "policy.json", out / "policy.json")
    env = {**os.environ, "DT149_DATA_SOURCE": "xml", "PYTHONIOENCODING": "utf-8"}
    for k, seed in enumerate(proto["runs"]["seeds"], start=1):
        r = subprocess.run([sys.executable, "-m", "src.tech_eval2", "--run", str(k), "--seed", str(seed), "--out", str(out)],
                           cwd=PROJECT_ROOT, env=env, capture_output=True, text=True, encoding="utf-8")
        with open(out / "run.log", "a", encoding="utf-8") as fh:
            fh.write(f"--- run {k} seed {seed} exit {r.returncode}\n")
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
