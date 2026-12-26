"""Data manifest + data-quality statistics + EDA charts for the raw LAB evidence (read-only on data/raw).

    python -m src.data_manifest

Writes data/manifest/data_manifest.csv, data/manifest/data_quality.json and
data/manifest/eda/*.png. Every value is computed from the files in data/raw/nmap.
"""

from __future__ import annotations

import csv
import hashlib
import json
import sys
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

from src import risk_engine
from src.parsers import nmap_parser

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data" / "manifest"
ROLE = {"official": "bằng chứng chính thức (S03)", "initial": "quét thử trước khi khóa policy (pilot) – KHÔNG dùng"}


def _role(name: str) -> str:
    return ROLE["official"] if name.startswith(nmap_parser.OFFICIAL_PREFIX) else (
        ROLE["initial"] if name.startswith("dt149_nmap_initial") else "tệp phụ trợ")


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    raw = nmap_parser.NMAP_RAW_DIR
    collected = (raw / "collected_at.txt").read_text(encoding="utf-8").strip() if (raw / "collected_at.txt").exists() else ""
    rows, quality = [], {}
    for p in sorted(raw.iterdir()):
        if not p.is_file():
            continue
        rec = {"file_name": p.name, "format": p.suffix.lstrip(".") or "txt", "size_bytes": p.stat().st_size,
               "sha256": hashlib.sha256(p.read_bytes()).hexdigest(), "role": _role(p.name),
               "origin": "self-generated authorized laboratory data (Kali → Metasploitable 2, VMware Host-only)",
               "license": "Không áp dụng – dữ liệu do nhóm tự tạo trong LAB được phép",
               "collected_at": collected, "records": "", "schema": ""}
        if p.suffix == ".xml":
            ev = nmap_parser.parse_file(p)
            ports = [x for h in ev.hosts for x in h.ports]
            open_ = [x for x in ports if x.state == "open"]
            keys = [(x.ip_address, x.protocol, x.port) for x in ports]
            dup = len(keys) - len(set(keys))
            fields = ("ip_address", "protocol", "port", "state", "service_name", "product", "version")
            missing = {f: sum(1 for x in open_ if getattr(x, f) in (None, "")) for f in fields}
            rec.update(records=len(ports), schema="host(ip) → port(protocol, portid, state, service name/product/version/method/conf)",
                       scanner_version=ev.scanner_version, scan_args=ev.scan_args)
            quality[p.name] = {
                "role": rec["role"], "hosts": len(ev.hosts), "ports_listed": len(ports), "open": len(open_),
                "state_counts": dict(Counter(x.state for x in ports)), "duplicates_ip_protocol_port": dup,
                "missing_in_open_ports": missing,
                "service_method": dict(Counter(x.service_method or "(none)" for x in open_)),
                "services": dict(Counter(x.service_name or "(không nhận diện)" for x in open_).most_common()),
                "scan_args": ev.scan_args, "scanner_version": ev.scanner_version,
                "scan_started_at": str(ev.scan_started_at)}
        rows.append(rec)
    OUT.mkdir(parents=True, exist_ok=True)
    cols = ["file_name", "role", "format", "size_bytes", "sha256", "records", "schema", "origin", "license", "collected_at"]
    with open(OUT / "data_manifest.csv", "w", encoding="utf-8-sig", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=cols, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)

    off = next(k for k in quality if k.startswith(nmap_parser.OFFICIAL_PREFIX))
    policy = risk_engine.load_policy()
    ev = nmap_parser.parse_file(raw / off)
    prepared, _ = risk_engine.prepare_findings(ev.open_ports)
    high = set(policy["high_risk_services"]["services"])
    base = set(policy["approved_service_baseline"]["services"])
    groups, hr_raw = Counter(), set()
    for f in prepared:
        canonical, _ = risk_engine.normalize_service(f, policy)
        if canonical in high:
            hr_raw.add(f.service_name)
        groups["rủi ro cao (KPI-1)" if canonical in high else "danh mục cho phép" if canonical in base
               else "ngoài danh mục, không thuộc nhóm rủi ro cao"] += 1
    quality["policy_groups_official"] = {"policy_version": policy["policy_version"], **groups}
    quality["split"] = "Không áp dụng – không huấn luyện mô hình dự đoán (no predictive model is trained)."
    quality["generated_at"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
    (OUT / "data_quality.json").write_text(json.dumps(quality, ensure_ascii=False, indent=2), encoding="utf-8")

    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.rcParams.update({"font.family": "Segoe UI", "font.size": 10, "axes.spines.top": False, "axes.spines.right": False})
    (OUT / "eda").mkdir(exist_ok=True)
    svc = quality[off]["services"]
    names = list(svc)[::-1]
    fig, ax = plt.subplots(figsize=(6.4, 4.6), dpi=200)
    ax.barh(names, [svc[n] for n in names], color=["#2563EB" if n in hr_raw else "#9CA3AF" for n in names])
    ax.set_xlabel("Số port đang mở")
    ax.set_title(f"{quality[off]['open']} dịch vụ mở theo tên Nmap (xanh = nhóm rủi ro cao, policy 1.2)", fontsize=10, loc="left")
    ax.set_xticks(range(0, max(svc.values()) + 1))
    fig.tight_layout()
    fig.savefig(OUT / "eda" / "services_official.png")
    plt.close(fig)

    g = quality["policy_groups_official"]
    labels = [k for k in g if k != "policy_version"]
    fig, ax = plt.subplots(figsize=(6.4, 2.4), dpi=200)
    left = 0
    colors = {"rủi ro cao (KPI-1)": "#2563EB", "danh mục cho phép": "#D1D5DB", "ngoài danh mục, không thuộc nhóm rủi ro cao": "#93C5FD"}
    for lab in labels:
        ax.barh([0], [g[lab]], left=left, color=colors.get(lab, "#9CA3AF"))
        ax.text(left + g[lab] / 2, 0, f"{g[lab]}", ha="center", va="center", fontsize=11)
        left += g[lab]
    ax.set_yticks([])
    ax.set_xlim(0, left)
    ax.set_xlabel("Số dịch vụ mở")
    ax.legend([plt.Rectangle((0, 0), 1, 1, color=colors[l]) for l in labels], labels, frameon=False, ncol=1,
              fontsize=8, loc="upper center", bbox_to_anchor=(0.5, -0.45))
    ax.set_title("Phân nhóm 24 dịch vụ theo policy 1.2", fontsize=10, loc="left")
    fig.tight_layout()
    fig.savefig(OUT / "eda" / "policy_groups.png")
    plt.close(fig)
    print(json.dumps({k: v for k, v in quality.items() if k != off}, ensure_ascii=False, indent=1)[:1500])
    print(json.dumps({k: quality[off][k] for k in ("hosts", "ports_listed", "open", "duplicates_ip_protocol_port", "missing_in_open_ports", "service_method")}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
