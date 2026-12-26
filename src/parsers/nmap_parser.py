"""Parse official Nmap evidence: data/raw/nmap/<OFFICIAL_PREFIX>*.xml
(.xml = machine-readable evidence, .nmap = human-readable companion).

Nothing here invents data: every host, port and service comes from the XML
file itself. If no XML exists yet, parse_all() returns an empty list and
callers should report WAITING_MESSAGE.
"""

from __future__ import annotations

import hashlib
import sys
import xml.etree.ElementTree as ET
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
NMAP_RAW_DIR = PROJECT_ROOT / "data" / "raw" / "nmap"
OFFICIAL_PREFIX = "dt149_s03_official_"  # pilot files (e.g. dt149_nmap_initial.*) are not official evidence
WAITING_MESSAGE = "waiting for real Nmap evidence"


@dataclass
class PortRecord:
    ip_address: str
    protocol: str
    port: int
    state: str
    service_name: str | None
    product: str | None
    version: str | None
    # How Nmap identified the service: method 'probed' (banner/probe) or 'table'
    # (guessed from the port number only), conf 0-10, tunnel e.g. 'ssl'.
    service_method: str | None = None
    service_conf: int | None = None
    tunnel: str | None = None


@dataclass
class HostRecord:
    ip_address: str
    hostname: str | None
    mac_address: str | None
    ports: list[PortRecord] = field(default_factory=list)


@dataclass
class ScanEvidence:
    file_name: str
    file_path: str
    sha256: str
    nmap_file_name: str | None
    nmap_sha256: str | None
    scanner: str | None
    scanner_version: str | None
    scan_args: str | None
    scan_started_at: datetime | None
    hosts: list[HostRecord] = field(default_factory=list)

    @property
    def open_ports(self) -> list[PortRecord]:
        return [p for h in self.hosts for p in h.ports if p.state == "open"]


def sha256_of(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


def find_xml_files(raw_dir: Path = NMAP_RAW_DIR, prefix: str = OFFICIAL_PREFIX) -> list[Path]:
    if not raw_dir.is_dir():
        return []
    return sorted(raw_dir.glob(f"{prefix}*.xml"))


def _host_address(host: ET.Element, addrtype: str) -> str | None:
    for addr in host.findall("address"):
        if addr.get("addrtype") == addrtype:
            return addr.get("addr")
    return None


def parse_file(xml_path: Path) -> ScanEvidence:
    try:
        root = ET.parse(xml_path).getroot()
    except ET.ParseError as exc:
        raise ValueError(f"{xml_path.name} is not well-formed XML: {exc}") from exc
    if root.tag != "nmaprun":
        raise ValueError(f"{xml_path.name} is not an Nmap XML file (root <{root.tag}>)")

    start = root.get("start")
    nmap_path = xml_path.with_suffix(".nmap")

    evidence = ScanEvidence(
        file_name=xml_path.name,
        file_path=str(xml_path.relative_to(PROJECT_ROOT)) if xml_path.is_relative_to(PROJECT_ROOT) else str(xml_path),
        sha256=sha256_of(xml_path),
        nmap_file_name=nmap_path.name if nmap_path.exists() else None,
        nmap_sha256=sha256_of(nmap_path) if nmap_path.exists() else None,
        scanner=root.get("scanner"),
        scanner_version=root.get("version"),
        scan_args=root.get("args"),
        scan_started_at=datetime.fromtimestamp(int(start), tz=timezone.utc) if start else None,
    )

    for host in root.findall("host"):
        ip = _host_address(host, "ipv4") or _host_address(host, "ipv6")
        if ip is None:
            continue
        hostname_el = host.find("hostnames/hostname")
        record = HostRecord(
            ip_address=ip,
            hostname=hostname_el.get("name") if hostname_el is not None else None,
            mac_address=_host_address(host, "mac"),
        )
        for port in host.findall("ports/port"):
            portid = port.get("portid")
            if not portid or not portid.isdigit() or not port.get("protocol"):
                raise ValueError(f"{xml_path.name}: <port> without valid protocol/portid ({portid!r})")
            state_el = port.find("state")
            service_el = port.find("service")
            record.ports.append(PortRecord(
                ip_address=ip,
                protocol=port.get("protocol"),
                port=int(portid),
                state=state_el.get("state") if state_el is not None else "unknown",
                service_name=service_el.get("name") if service_el is not None else None,
                product=service_el.get("product") if service_el is not None else None,
                version=service_el.get("version") if service_el is not None else None,
                service_method=service_el.get("method") if service_el is not None else None,
                service_conf=int(service_el.get("conf")) if service_el is not None and service_el.get("conf") else None,
                tunnel=service_el.get("tunnel") if service_el is not None else None,
            ))
        evidence.hosts.append(record)

    return evidence


def parse_all(raw_dir: Path = NMAP_RAW_DIR, prefix: str = OFFICIAL_PREFIX) -> list[ScanEvidence]:
    return [parse_file(p) for p in find_xml_files(raw_dir, prefix)]


def main() -> int:
    files = find_xml_files()
    if not files:
        print(f"[DT149] {WAITING_MESSAGE}: no {OFFICIAL_PREFIX}*.xml in {NMAP_RAW_DIR}")
        return 1
    for ev in parse_all():
        print(f"{ev.file_name}  sha256={ev.sha256}  nmap={ev.nmap_file_name or 'MISSING'}")
        print(f"  args: {ev.scan_args}")
        for p in ev.open_ports:
            print(f"  {p.ip_address} {p.protocol}/{p.port} {p.state} {p.service_name} {p.product or ''} {p.version or ''}".rstrip())
    return 0


if __name__ == "__main__":
    sys.exit(main())
