"""Shared fixtures. XML snippets written to tmp_path are synthetic UNIT-TEST inputs only;
they are never placed in data/raw and never shown as LAB evidence."""

from __future__ import annotations

import shutil
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src import risk_engine  # noqa: E402
from src.parsers import nmap_parser  # noqa: E402

OFFICIAL_XML = sorted(nmap_parser.NMAP_RAW_DIR.glob(f"{nmap_parser.OFFICIAL_PREFIX}*.xml"))


@pytest.fixture
def policy() -> dict:
    return risk_engine.load_policy()


@pytest.fixture
def official_xml() -> Path:
    if not OFFICIAL_XML:
        pytest.skip("no official Nmap evidence in data/raw/nmap")
    return OFFICIAL_XML[-1]


@pytest.fixture
def raw_copy(tmp_path, official_xml) -> Path:
    """Copy of the real evidence directory, so negative tests can tamper with it safely."""
    dst = tmp_path / "raw"
    dst.mkdir()
    for p in nmap_parser.NMAP_RAW_DIR.iterdir():
        if p.is_file():
            shutil.copy2(p, dst / p.name)
    return dst


def make_xml(path: Path, ports: list[tuple], ip: str = "10.0.0.1", start: int = 1700000000) -> Path:
    """ports: (portid, state, service_name|None, extra_attrs str)."""
    rows = []
    for portid, state, name, extra in ports:
        svc = f'<service name="{name}" {extra}/>' if name else ""
        rows.append(f'<port protocol="tcp" portid="{portid}"><state state="{state}"/>{svc}</port>')
    path.write_text(
        f'<?xml version="1.0"?>\n<nmaprun scanner="nmap" version="7.99" args="nmap -sV {ip}" start="{start}">\n'
        f'<host><status state="up"/>\n<address addr="{ip}" addrtype="ipv4"/>\n<ports>\n' + "\n".join(rows)
        + "\n</ports>\n</host>\n</nmaprun>\n", encoding="utf-8")
    return path


def rec(port: int, name: str | None, state: str = "open", ip: str = "10.0.0.1", **kw) -> nmap_parser.PortRecord:
    return nmap_parser.PortRecord(ip, "tcp", port, state, name, None, None, **kw)
