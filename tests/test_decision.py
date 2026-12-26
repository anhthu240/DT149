import ast
from pathlib import Path

import pandas as pd
import pytest

from src import decision as D
from src import evidence as E
from src import risk_engine as R

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture
def xml_brief(policy, official_xml):
    return D.build_brief(D.snapshot_from_xml(), policy)


def sql_like_frames(snap: D.Snapshot, brief: dict, **override) -> dict:
    """Frames shaped like db.fetch_snapshot_frames, built from the real evidence (no DB)."""
    findings = snap.findings.copy()
    findings["finding_id"] = range(1, len(findings) + 1)
    snap2 = D.Snapshot(D.SOURCE_SQL, snap.evidence, findings)
    b = D.build_brief(snap2, R.load_policy())
    kpis = pd.DataFrame([{"kpi_id": k["kpi_id"], "current_value": k["value"], "status": k["status"],
                          "policy_version": b["policy_version"], "computed_from_evidence_id": b["scanning"]["evidence_id"]}
                         for k in b["interpretation"]["kpis"]])
    mapping = pd.DataFrame([{"kpi_id": k["kpi_id"], "finding_id": c["finding_id"], "reason": c["reason"]}
                            for k in b["interpretation"]["kpis"] for c in k["contributing"]])
    risks = pd.DataFrame([{"risk_id": b["interpretation"]["risk_id"], "appetite_status": b["interpretation"]["appetite_status"]}])
    options = pd.DataFrame([{"option_id": o["option_id"], "code": o["code"]} for o in b["action"]["options"]])
    frames = {"evidence": snap.evidence, "findings": findings, "kpis": kpis, "risks": risks, "mapping": mapping, "options": options}
    frames.update(override)
    return frames


def test_brief_structure(xml_brief):
    b = xml_brief
    assert b["status"] == D.READY
    assert {"scanning", "interpretation", "action", "trace", "explanation", "consistency"} <= set(b)
    assert b["scanning"]["n_open"] == len(b["scanning"]["findings"])
    assert b["action"]["advisory_only"] is True
    assert [e["step"] for e in b["explanation"]][:2] == ["Scanning", "Interpretation"]


def test_trace_reaches_raw_evidence(xml_brief):
    driver = xml_brief["action"]["driver_kpi"]
    rows = [t for t in xml_brief["trace"] if t["kpi_id"] == driver]
    assert rows, "driver KPI must be traceable to findings"
    for t in rows:
        assert t["integrity"] == E.OK and t["xml_line"] is not None and t["sha256"]
        line = (E.NMAP_RAW_DIR / t["evidence_file"]).read_text(encoding="utf-8").splitlines()[t["xml_line"] - 1]
        assert f'portid="{t["port"]}"' in line


def test_kpi_values_match_contributing_findings(xml_brief):
    for k in xml_brief["interpretation"]["kpis"]:
        if k["unit"] == "%":
            assert k["value"] == round(len(k["contributing"]) / xml_brief["scanning"]["n_open"] * 100, 2)
        else:
            assert k["value"] == len(k["contributing"])


def test_brief_is_deterministic(policy, official_xml):
    a = D.build_brief(D.snapshot_from_xml(), policy)
    b = D.build_brief(D.snapshot_from_xml(), policy)
    assert D.brief_digest(a) == D.brief_digest(b)


def test_alias_change_changes_digest(policy, official_xml):
    snap = D.snapshot_from_xml()
    assert D.brief_digest(D.build_brief(snap, policy)) != D.brief_digest(D.build_brief(snap, policy, use_aliases=False))


def test_empty_snapshot_waits(policy):
    b = D.build_brief(D.Snapshot(D.SOURCE_SQL, pd.DataFrame(), pd.DataFrame()), policy)
    assert b["status"] == D.WAITING and "action" not in b


def test_tampered_evidence_is_detected(policy, official_xml, raw_copy):
    snap = D.snapshot_from_xml()
    target = raw_copy / official_xml.name
    target.write_bytes(target.read_bytes().replace(b"telnet", b"telnex", 1))
    tampered = D.Snapshot(D.SOURCE_SQL, snap.evidence, snap.findings, raw_dir=raw_copy)
    b = D.build_brief(tampered, policy)
    assert b["scanning"]["integrity"]["status"] == E.MISMATCH
    assert b["scanning"]["integrity"]["reference_status"] == E.MISMATCH
    assert all(t["integrity"] == E.MISMATCH for t in b["trace"])
    assert any("toàn vẹn" in e["text"] for e in b["explanation"])


def test_missing_evidence_file(policy, official_xml, raw_copy):
    snap = D.snapshot_from_xml()
    (raw_copy / official_xml.name).unlink()
    b = D.build_brief(D.Snapshot(D.SOURCE_SQL, snap.evidence, snap.findings, raw_dir=raw_copy), policy)
    assert b["scanning"]["integrity"]["status"] == E.MISSING
    assert all(t["xml_line"] is None for t in b["trace"])


def test_path_traversal_rejected():
    for bad in ("../secret.xml", "..\\x.xml", "a/b.xml"):
        with pytest.raises(ValueError):
            E.resolve(bad)


def test_consistency_ok_when_db_matches(policy, official_xml, xml_brief):
    snap = D.snapshot_from_xml()
    frames = sql_like_frames(snap, xml_brief)
    b = D.build_brief(D.snapshot_from_frames(frames), policy)
    assert b["consistency"]["checked"] and b["consistency"]["issues"] == []


def test_consistency_flags_stale_db(policy, official_xml, xml_brief):
    snap = D.snapshot_from_xml()
    frames = sql_like_frames(snap, xml_brief)
    stale = frames["kpis"].copy()
    stale.loc[stale.kpi_id == "KPI-1", "current_value"] = 0
    stale.loc[stale.kpi_id == "KPI-1", "policy_version"] = "1.0-locked-pre-official-scan"
    mapping = frames["mapping"].iloc[1:]
    b = D.build_brief(D.snapshot_from_frames({**frames, "kpis": stale, "mapping": mapping}), policy)
    text = " ".join(b["consistency"]["issues"])
    assert "KPI-1: DB lưu 0" in text and "policy 1.0" in text and "KPI→Finding" in text


def test_consistency_flags_option_mismatch(policy, official_xml, xml_brief):
    snap = D.snapshot_from_xml()
    frames = sql_like_frames(snap, xml_brief)
    b = D.build_brief(D.snapshot_from_frames({**frames, "options": frames["options"].iloc[:2]}), policy)
    assert any("Phương án" in x for x in b["consistency"]["issues"])


def test_decision_record_states_advisory(xml_brief):
    md = D.decision_record_markdown(xml_brief)
    assert "không thực thi" in md and xml_brief["scanning"]["sha256"] in md


# ---- no automatic risk treatment / no writes from presentation & decision layers
PRESENTATION = ["src/app.py", "src/views.py", "src/decision.py", "src/risk_engine.py", "src/evidence.py",
                "src/data_source.py", "src/experiment_app.py"]
FORBIDDEN_CALLS = {"ingest_evidence", "store_evaluation", "sync_policy", "apply_schema", "system", "Popen", "run", "remove", "unlink"}
FORBIDDEN_IMPORTS = {"subprocess", "socket", "requests", "urllib", "paramiko", "shutil"}


@pytest.mark.parametrize("rel", PRESENTATION)
def test_no_side_effect_calls(rel):
    path = ROOT / rel
    if not path.exists():
        pytest.skip(f"{rel} not present")
    tree = ast.parse(path.read_text(encoding="utf-8"))
    for node in ast.walk(tree):
        if isinstance(node, (ast.Import, ast.ImportFrom)):
            mods = [a.name for a in node.names] if isinstance(node, ast.Import) else [node.module or ""]
            assert not any(m.split(".")[0] in FORBIDDEN_IMPORTS for m in mods), f"{rel} imports {mods}"
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute):
            assert node.func.attr not in FORBIDDEN_CALLS, f"{rel} calls {node.func.attr}"
