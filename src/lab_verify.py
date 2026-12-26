"""DT149 LAB verification without Nmap: is the S03 service state still there on the live LAB VM?

    python -m src.lab_verify --lock     # once, before the first packet (refuses to re-lock)
    python -m src.lab_verify            # 3 full TCP connect passes over 1-65535, then aggregate
    python -m src.lab_verify --study lab_verify2 [--lock]   # follow-up study (readiness gate, 20 s banners)

Pre-registered protocol: experiments/lab_verify/protocol.json (locked by protocol.lock).
Safety: refuses any target outside the host-only LAB subnet and any target whose ARP MAC differs from
the MAC recorded in the official scan. TCP connect only; no login, no password, no exploit, no VM change.
"""

from __future__ import annotations

import argparse
import hashlib
import ipaddress
import json
import re
import socket
import subprocess
import sys
import time
import xml.etree.ElementTree as ET
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
EVAL_DIR = PROJECT_ROOT / "experiments" / "lab_verify"
PROTOCOL = EVAL_DIR / "protocol.json"
LOCK = EVAL_DIR / "protocol.lock"
RUNS_DIR = EVAL_DIR / "runs"
SETTINGS = {"banner_timeout_s": 3, "banner_parallel": False, "readiness_gate": None}  # study 1 values


def use_study(name: str) -> None:
    global EVAL_DIR, PROTOCOL, LOCK, RUNS_DIR
    EVAL_DIR = PROJECT_ROOT / "experiments" / name
    PROTOCOL, LOCK, RUNS_DIR = EVAL_DIR / "protocol.json", EVAL_DIR / "protocol.lock", EVAL_DIR / "runs"
D1 = PROJECT_ROOT / "data" / "raw" / "nmap" / "dt149_s03_official_20261020.xml"
LAB_NET = ipaddress.ip_network("192.168.182.0/24")
DYNAMIC_RPC = {34572}  # nlockmgr in D1: port assigned by rpcbind at boot (protocol v1.1 amendment)

# Hand-written from the policy text (not read from config/policy.json): high-risk services and their Nmap aliases.
HIGH_RISK_PROTOCOL = {"ftp", "telnet"}                    # verifiable from the server's own bytes
HIGH_RISK_PORT_ONLY = {512: "exec", 513: "login", 514: "shell"}  # r-services: no banner, identity by port only


def sha256_file(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def d1_open_ports() -> tuple[set[int], str]:
    root = ET.parse(D1).getroot()
    mac = next(a.get("addr") for a in root.iter("address") if a.get("addrtype") == "mac")
    ports = {int(p.get("portid")) for p in root.iter("port")
             if p.get("protocol") == "tcp" and p.find("state").get("state") == "open"}
    return ports, mac


def arp_mac(ip: str) -> str | None:
    out = subprocess.run(["arp", "-a", ip], capture_output=True, text=True).stdout
    m = re.search(re.escape(ip) + r"\s+([0-9a-fA-F-]{17})", out)
    return m.group(1).replace("-", ":").upper() if m else None


def probe(ip: str, port: int, timeout: float) -> bool:
    try:
        with socket.create_connection((ip, port), timeout=timeout):
            return True
    except OSError:
        return False


def banner(ip: str, port: int) -> bytes:
    wait = SETTINGS["banner_timeout_s"]
    try:
        with socket.create_connection((ip, port), timeout=3) as s:
            s.settimeout(wait)
            if port in (80, 8180):
                s.sendall(b"HEAD / HTTP/1.0\r\n\r\n")
            data = b""
            end = time.monotonic() + wait
            while time.monotonic() < end and len(data) < 512:
                try:
                    chunk = s.recv(512)
                except socket.timeout:
                    break
                if not chunk:
                    break
                data += chunk
                if b"\n" in data or data.startswith(b"\xff"):
                    break
            return data
    except OSError as e:
        return f"<error {type(e).__name__}>".encode()


def identify(port: int, data: bytes) -> str:
    if not data or data.startswith(b"<error"):
        return "port_only:" + HIGH_RISK_PORT_ONLY[port] if port in HIGH_RISK_PORT_ONLY else "no_banner"
    first = data.split(b"\n", 1)[0]
    if b"\xff" in data[:3]:
        return "telnet"
    if first.startswith(b"SSH-"):
        return "ssh"
    if first.startswith(b"220") and b"SMTP" in first.upper():
        return "smtp"
    if first.startswith(b"220") and port != 25:
        return "ftp"
    if data.startswith(b"HTTP/"):
        return "http"
    return "other_banner"


def one_pass(ip: str, workers: int = 400, timeout: float = 0.6) -> dict:
    t0 = time.perf_counter()
    with ThreadPoolExecutor(workers) as ex:
        states = list(ex.map(lambda p: probe(ip, p, timeout), range(1, 65536)))
    open_ports = sorted(p for p, ok in zip(range(1, 65536), states) if ok)
    if SETTINGS["banner_parallel"]:
        with ThreadPoolExecutor(max(1, len(open_ports))) as ex:
            grabbed = list(ex.map(lambda p: banner(ip, p), open_ports))
    else:
        grabbed = [banner(ip, p) for p in open_ports]
    services = {p: {"identified_as": identify(p, b), "first_bytes_hex": b[:64].hex()} for p, b in zip(open_ports, grabbed)}
    return {"open_ports": open_ports, "services": services, "duration_s": round(time.perf_counter() - t0, 1)}


def evaluate(scan: dict, d1_ports: set[int]) -> dict:
    sv = scan["services"]
    verified = sorted(p for p, s in sv.items() if s["identified_as"] in HIGH_RISK_PROTOCOL)
    port_only = sorted(p for p, s in sv.items() if s["identified_as"].startswith("port_only:"))
    lower, upper = len(verified), len(verified) + len(port_only)
    status = "EXCEEDED" if lower > 0 else ("UNCERTAIN" if upper > 0 else "WITHIN")
    fixed = d1_ports - DYNAMIC_RPC
    return {
        "d1_fixed_still_open": len(fixed & set(scan["open_ports"])), "d1_fixed": len(fixed),
        "d1_missing_now": sorted(d1_ports - set(scan["open_ports"])),
        "extra_not_in_d1": sorted(set(scan["open_ports"]) - d1_ports),
        "kpi1_verified_ports": verified, "kpi1_port_only_ports": port_only,
        "kpi1_lower": lower, "kpi1_upper": upper, "status": status,
        "recommended": {"EXCEEDED": "O2", "WITHIN": "O1"}.get(status, "undecided"),
    }


def run(out: Path, n: int, ip: str) -> int:
    if ipaddress.ip_address(ip) not in LAB_NET:
        print(f"[DT149] {ip} nằm ngoài mạng LAB {LAB_NET}; từ chối.")
        return 2
    d1_ports, d1_mac = d1_open_ports()
    probe(ip, 22, 1.0)  # fill the ARP cache before reading it
    mac = arp_mac(ip)
    if mac != d1_mac.upper():
        print(f"[DT149] MAC của {ip} là {mac}, khác {d1_mac} trong file quét chính thức; từ chối.")
        return 2
    out.mkdir(parents=True, exist_ok=True)
    runs = []
    log = out / "run.log"
    if SETTINGS["readiness_gate"]:
        ok_since = None
        while True:
            now = time.monotonic()
            if probe(ip, 22, 2.0):
                ok_since = ok_since or now
                if now - ok_since >= 600:
                    break
            else:
                ok_since = None
            time.sleep(30)
        with log.open("a", encoding="utf-8") as f:
            f.write(f"{datetime.now(timezone.utc).isoformat(timespec='seconds')} readiness gate passed (port 22 up for 600 s)\n")
    for k in range(1, n + 1):
        started = datetime.now(timezone.utc).isoformat(timespec="seconds")
        mac_k = arp_mac(ip)
        scan = one_pass(ip)
        rec = {"run": k, "started_utc": started, "target": ip, "arp_mac": mac_k, **scan, "evaluation": evaluate(scan, d1_ports)}
        (out / f"run_{k}.json").write_text(json.dumps(rec, indent=2, ensure_ascii=False), encoding="utf-8")
        with log.open("a", encoding="utf-8") as f:
            f.write(f"{started} run {k}: {len(scan['open_ports'])} open, {scan['duration_s']} s, mac {mac_k}\n")
        runs.append(rec)
        print(f"[DT149] run {k}: {len(scan['open_ports'])} port mở, {scan['duration_s']} s")
    ev = [r["evaluation"] for r in runs]
    verdicts = {
        "LV1": all(r["arp_mac"] == d1_mac.upper() for r in runs),
        "LV2": all(e["d1_fixed_still_open"] == e["d1_fixed"] for e in ev),
        "LV3": all({21, 23, 2121} <= set(e["kpi1_verified_ports"]) for e in ev),
        "LV4": all(e["kpi1_lower"] > 0 and e["recommended"] == "O2" for e in ev),
    }
    summary = {"protocol_sha256": sha256_file(PROTOCOL), "settings": SETTINGS, "d1_sha256": sha256_file(D1), "n_runs": n,
               "identical_open_sets": len({tuple(r["open_ports"]) for r in runs}) == 1,
               "per_run": [{"run": r["run"], "n_open": len(r["open_ports"]), "duration_s": r["duration_s"], **r["evaluation"]} for r in runs],
               "services_run1": {p: s["identified_as"] for p, s in runs[0]["services"].items()},
               "verdicts": verdicts,
               "environment": {"python": sys.version.split()[0], "platform": sys.platform}}
    (out / "summary.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")
    files = sorted(p for p in out.iterdir() if p.name != "SHA256SUMS.txt")
    (out / "SHA256SUMS.txt").write_text("".join(f"{sha256_file(p)}  {p.name}\n" for p in files), encoding="utf-8")
    print("[DT149] " + ", ".join(f"{k} {'ĐẠT' if v else 'KHÔNG ĐẠT'}" for k, v in verdicts.items()))
    return 0 if all(verdicts.values()) else 3


def report() -> int:
    """Compare both studies with the pipeline on D1: one chart + one table, from the saved summaries only."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    rows = []
    for name, label in (("lab_verify", "Đợt 1 (3 s, không chờ)"), ("lab_verify2", "Đợt 2 (20 s, chờ 10 phút)")):
        for d in sorted((PROJECT_ROOT / "experiments" / name / "runs").glob("*/summary.json")):
            s = json.loads(d.read_text(encoding="utf-8"))
            for r in s["per_run"]:
                rows.append({"study": name, "label": f"{label} · lượt {r['run']}", "n_open": r["n_open"],
                             "lower": r["kpi1_lower"], "upper": r["kpi1_upper"], "rec": r["recommended"],
                             "verdicts": s["verdicts"], "run_dir": d.parent.relative_to(PROJECT_ROOT).as_posix()})
    if not rows:
        print("[DT149] Chưa có kết quả.")
        return 2
    out = PROJECT_ROOT / "experiments" / "lab_verify2" / "so_sanh_hai_dot.png"
    fig, ax = plt.subplots(figsize=(10, 4.2), dpi=150)
    x = range(len(rows))
    ax.bar([i - 0.2 for i in x], [r["lower"] for r in rows], 0.4, label="KPI-1 cận dưới (xác minh bằng banner)", color="#2563EB")
    ax.bar([i + 0.2 for i in x], [r["upper"] for r in rows], 0.4, label="KPI-1 cận trên (+ chỉ theo số port)", color="#93C5FD")
    ax.axhline(6, color="#111827", lw=1, ls="--")
    ax.text(len(rows) - 0.5, 6.1, "pipeline, policy 1.2 trên D1 = 6", ha="right", fontsize=8)
    ax.axhline(3, color="#6B7280", lw=1, ls=":")
    ax.text(len(rows) - 0.5, 3.1, "policy 1.0 = 3", ha="right", fontsize=8, color="#6B7280")
    for i, r in enumerate(rows):
        ax.text(i, -0.9, f"{r['n_open']} port\n{r['rec']}", ha="center", fontsize=8)
    ax.set_xticks(list(x), [r["label"] for r in rows], fontsize=7, rotation=12)
    ax.set_ylim(-1.4, 7.5)
    ax.set_ylabel("Số dịch vụ rủi ro cao")
    ax.set_title("Kiểm tra LAB trực tiếp ngày 18/12/2026 (không dùng Nmap) so với pipeline", fontsize=10, loc="left")
    ax.spines[["top", "right"]].set_visible(False)
    ax.legend(fontsize=8, frameon=False, loc="upper left")
    fig.tight_layout()
    fig.savefig(out)
    print(f"[DT149] {out.relative_to(PROJECT_ROOT)}")
    return 0


def main(argv: list[str] | None = None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser()
    ap.add_argument("--lock", action="store_true")
    ap.add_argument("--runs", type=int, default=3)
    ap.add_argument("--out", type=Path)
    ap.add_argument("--study", default="lab_verify")
    ap.add_argument("--report", action="store_true")
    a = ap.parse_args(argv)
    if a.report:
        return report()
    use_study(a.study)
    if a.lock:
        if LOCK.exists():
            print(f"[DT149] {LOCK.name} đã tồn tại; không khóa lại.")
            return 2
        LOCK.write_text(json.dumps({"protocol_sha256": sha256_file(PROTOCOL),
                                    "locked_utc": datetime.now(timezone.utc).isoformat(timespec="seconds")}, indent=2), encoding="utf-8")
        print("[DT149] Đã khóa protocol: " + sha256_file(PROTOCOL)[:16] + "…")
        return 0
    if not LOCK.exists() or json.loads(LOCK.read_text(encoding="utf-8"))["protocol_sha256"] != sha256_file(PROTOCOL):
        print("[DT149] Protocol chưa khóa hoặc đã bị sửa sau khi khóa; từ chối chạy.")
        return 2
    proto = json.loads(PROTOCOL.read_text(encoding="utf-8"))
    SETTINGS.update(proto.get("settings", {}))
    out = a.out or RUNS_DIR / datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    return run(out, a.runs, proto["scope_and_safety"]["target_ip"])


if __name__ == "__main__":
    raise SystemExit(main())
