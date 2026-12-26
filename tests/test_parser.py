import re

import pytest

from src import evidence
from src.parsers import nmap_parser
from tests.conftest import make_xml


def _ports_from_nmap_text(path):
    """Independent oracle: open ports listed in the human-readable .nmap companion."""
    out = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        m = re.match(r"^(\d+)/(tcp|udp)\s+open\s+(\S+)", line)
        if m:
            out[int(m.group(1))] = m.group(3).rstrip("?")
    return out


def test_official_xml_matches_nmap_companion(official_xml):
    ev = nmap_parser.parse_file(official_xml)
    companion = official_xml.with_suffix(".nmap")
    assert ev.nmap_file_name == companion.name
    text_ports = _ports_from_nmap_text(companion)
    xml_ports = {p.port: (p.service_name or "unknown") for p in ev.open_ports}
    assert xml_ports == text_ports


def test_official_sha_matches_reference_file(official_xml):
    ref = evidence.load_reference_checksums()
    assert ref.get(official_xml.name) == nmap_parser.sha256_of(official_xml)


def test_service_identification_method_is_kept(official_xml):
    ev = nmap_parser.parse_file(official_xml)
    by_port = {p.port: p for p in ev.open_ports}
    guessed = [p for p in ev.open_ports if p.service_method == "table"]
    assert all(p.service_conf is not None and p.service_conf < 10 for p in guessed)
    assert all(by_port[p].service_method in ("probed", "table", None) for p in by_port)


def test_closed_ports_are_not_open_findings(tmp_path):
    x = make_xml(tmp_path / "a.xml", [(22, "open", "ssh", ""), (23, "closed", "telnet", ""), (80, "filtered", "http", "")])
    ev = nmap_parser.parse_file(x)
    assert [p.port for p in ev.open_ports] == [22]


def test_ssl_tunnel_attribute_parsed(tmp_path):
    x = make_xml(tmp_path / "a.xml", [(443, "open", "http", 'tunnel="ssl" method="probed" conf="10"')])
    p = nmap_parser.parse_file(x).open_ports[0]
    assert (p.tunnel, p.service_method, p.service_conf) == ("ssl", "probed", 10)


@pytest.mark.parametrize("content", ["<nmaprun><host>", "not xml at all"])
def test_malformed_xml_rejected(tmp_path, content):
    p = tmp_path / "bad.xml"
    p.write_text(content, encoding="utf-8")
    with pytest.raises(ValueError):
        nmap_parser.parse_file(p)


def test_wrong_root_rejected(tmp_path):
    p = tmp_path / "x.xml"
    p.write_text("<report/>", encoding="utf-8")
    with pytest.raises(ValueError):
        nmap_parser.parse_file(p)


def test_port_without_portid_rejected(tmp_path):
    p = tmp_path / "x.xml"
    p.write_text('<nmaprun><host><address addr="1.1.1.1" addrtype="ipv4"/><ports>'
                 '<port protocol="tcp"><state state="open"/></port></ports></host></nmaprun>', encoding="utf-8")
    with pytest.raises(ValueError):
        nmap_parser.parse_file(p)


def test_missing_directory_means_waiting(tmp_path):
    assert nmap_parser.parse_all(tmp_path / "nope") == []


def test_pilot_scan_is_not_official():
    names = [p.name for p in nmap_parser.find_xml_files()]
    assert all(n.startswith(nmap_parser.OFFICIAL_PREFIX) for n in names)
