"""Raw-evidence integrity and location helpers (read-only).

Used by the traceability layer to prove that a finding shown on the dashboard
still comes from the same, unmodified raw file:
  * recompute SHA-256 of the file on disk and compare it with the value stored in
    dbo.evidence_manifest and with data/raw/nmap/official_sha256.txt;
  * find the exact line of the <port> element inside the Nmap XML.
Nothing here writes to disk or to the database.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

from src.parsers import nmap_parser

PROJECT_ROOT = nmap_parser.PROJECT_ROOT
NMAP_RAW_DIR = nmap_parser.NMAP_RAW_DIR
REFERENCE_CHECKSUM_FILE = NMAP_RAW_DIR / "official_sha256.txt"

OK = "OK"
MISMATCH = "MISMATCH"
MISSING = "MISSING"
NOT_LISTED = "NOT_LISTED"

_ADDR_RE = re.compile(r'<address addr="([^"]+)" addrtype="(ipv4|ipv6)"')
_HOST_RE = re.compile(r"<host[\s>]")
_PORT_RE = re.compile(r'<port protocol="([^"]+)" portid="(\d+)"')


@dataclass
class IntegrityResult:
    file_name: str
    status: str                      # OK / MISMATCH / MISSING
    expected_sha256: str | None
    actual_sha256: str | None
    reference_status: str            # OK / MISMATCH / NOT_LISTED / MISSING (vs official_sha256.txt)


def resolve(file_name: str, raw_dir: Path = NMAP_RAW_DIR) -> Path:
    """Only files directly inside the raw evidence directory are accepted (no path traversal)."""
    if not file_name or "/" in file_name or "\\" in file_name or file_name in (".", "..") or ":" in file_name:
        raise ValueError(f"invalid evidence file name {file_name!r}")
    return raw_dir / file_name


def load_reference_checksums(path: Path = REFERENCE_CHECKSUM_FILE) -> dict[str, str]:
    if not path.exists():
        return {}
    out: dict[str, str] = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        parts = line.split()
        if len(parts) >= 2 and re.fullmatch(r"[0-9a-fA-F]{64}", parts[0]):
            out[Path(parts[-1]).name] = parts[0].lower()
    return out


@lru_cache(maxsize=32)
def _sha_cached(path_str: str, mtime_ns: int, size: int) -> str:
    return nmap_parser.sha256_of(Path(path_str))


def file_sha256(path: Path) -> str:
    st = path.stat()
    return _sha_cached(str(path), st.st_mtime_ns, st.st_size)


def verify(file_name: str, expected_sha256: str | None, raw_dir: Path = NMAP_RAW_DIR,
           reference: dict[str, str] | None = None) -> IntegrityResult:
    path = resolve(file_name, raw_dir)
    ref = load_reference_checksums(raw_dir / REFERENCE_CHECKSUM_FILE.name) if reference is None else reference
    expected = (expected_sha256 or "").strip().lower() or None
    if not path.exists():
        return IntegrityResult(file_name, MISSING, expected, None, MISSING)
    actual = file_sha256(path)
    status = OK if expected is not None and actual == expected else MISMATCH
    if path.name not in ref:
        ref_status = NOT_LISTED
    else:
        ref_status = OK if ref[path.name] == actual else MISMATCH
    return IntegrityResult(file_name, status, expected, actual, ref_status)


@lru_cache(maxsize=32)
def _port_lines(path_str: str, mtime_ns: int) -> dict[tuple[str, str, int], int]:
    index: dict[tuple[str, str, int], int] = {}
    current_ip: str | None = None
    with open(path_str, encoding="utf-8", errors="replace") as fh:
        for lineno, line in enumerate(fh, start=1):
            if _HOST_RE.search(line):
                current_ip = None
            m = _ADDR_RE.search(line)
            if m and current_ip is None:
                current_ip = m.group(1)
            for pm in _PORT_RE.finditer(line):
                if current_ip is not None:
                    index.setdefault((current_ip, pm.group(1), int(pm.group(2))), lineno)
    return index


def locate_port(file_name: str, ip: str, protocol: str, port: int, raw_dir: Path = NMAP_RAW_DIR) -> int | None:
    """Line number (1-based) of <port protocol=.. portid=..> for this host in the XML file, or None."""
    path = resolve(file_name, raw_dir)
    if not path.exists():
        return None
    return _port_lines(str(path), path.stat().st_mtime_ns).get((ip, protocol, int(port)))


@lru_cache(maxsize=8)
def _service_details(path_str: str, mtime_ns: int) -> dict[tuple[str, str, int], dict]:
    ev = nmap_parser.parse_file(Path(path_str))
    return {(p.ip_address, p.protocol, p.port): {"service_method": p.service_method,
                                                  "service_conf": p.service_conf,
                                                  "tunnel": p.tunnel}
            for h in ev.hosts for p in h.ports}


def service_details(file_name: str, raw_dir: Path = NMAP_RAW_DIR) -> dict[tuple[str, str, int], dict]:
    """How Nmap identified each port (method/conf/tunnel), read from the raw XML; {} if file missing."""
    path = resolve(file_name, raw_dir)
    if not path.exists():
        return {}
    return _service_details(str(path), path.stat().st_mtime_ns)
