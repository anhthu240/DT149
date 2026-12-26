"""Experiment tooling. Records created here are written to tmp_path and marked as
unit-test fixtures; they are never stored in experiments/results/."""

import collections
import copy
import json

import pytest

from src import decision as D
from src.experiment import analyze, protocol as P, storage, tasks


@pytest.fixture
def proto():
    return P.load_protocol()


@pytest.fixture
def brief(policy, official_xml):
    return D.build_brief(D.snapshot_from_xml(), policy)


# ---------------- protocol / assignment
def test_shipped_protocol_valid(proto):
    assert P.validate_protocol(proto) == []


def test_between_assignment_balanced_and_reproducible(proto):
    table = P.assignment_table(proto, 12)
    conds = [r["tasks"][0]["condition"] for r in table]
    assert collections.Counter(conds) == {"A": 4, "B": 4, "C": 4}
    for b in range(4):
        assert sorted(conds[3 * b:3 * b + 3]) == ["A", "B", "C"]
    assert P.assignment_table(proto, 12) == table
    other = dict(proto, seed=proto["seed"] + 1)
    assert [r["tasks"][0]["condition"] for r in P.assignment_table(other, 12)] != conds


def test_within_latin_balances_positions():
    p = dict(P.load_protocol(), design="within_latin", scenarios=["S01", "S02", "S03"])
    table = P.assignment_table(p, 6)
    for pos in range(3):
        assert collections.Counter(r["tasks"][pos]["condition"] for r in table) == {"A": 2, "B": 2, "C": 2}
    for r in table:
        assert len({t["scenario_id"] for t in r["tasks"]}) == 3      # never the same scenario twice


@pytest.mark.parametrize("mutate", [
    lambda p: p.update(design="within_latin"),          # only 1 scenario
    lambda p: p.update(design="random"),
    lambda p: p.update(seed="149"),
    lambda p: p["conditions"].pop("C"),
    lambda p: p.update(time_limit_s=0),
])
def test_invalid_protocol(proto, mutate):
    p = copy.deepcopy(proto)
    mutate(p)
    assert P.validate_protocol(p)


@pytest.mark.parametrize("code", ["", "p1", "X01", "P00", "P1"])
def test_bad_participant_code(proto, code):
    with pytest.raises(P.ProtocolError):
        P.assign(code, proto)


# ---------------- questions & answer key
def test_answer_key_derived_from_brief(brief):
    questions, key = tasks.build(brief, tasks.load_task("S03"))
    assert {q["id"] for q in questions} == {"C1", "C2", "C3", "C4", "C5", "T1", "T2", "T3", "T4"}
    assert all("answer" not in q and "answer_from" not in q for q in questions)
    k1 = next(k for k in brief["interpretation"]["kpis"] if k["kpi_id"] == brief["action"]["driver_kpi"])
    assert key["C3"]["correct"] == [k1["value"]]
    assert key["T3"]["correct"] == sorted({c["port"] for c in k1["contributing"]})
    assert key["C2"]["correct"] == [brief["interpretation"]["appetite_status"]]
    assert key["decision"]["reference"] == brief["action"]["recommended"]
    assert brief["scanning"]["evidence_file"] in key["T4"]["correct"]


def test_no_key_without_evidence(policy):
    with pytest.raises(ValueError):
        tasks.build(D.waiting_brief(policy, "x"), tasks.load_task("S03"))


def test_no_key_without_recommendation(brief):
    b = copy.deepcopy(brief)
    b["action"]["recommended"] = None
    with pytest.raises(ValueError):
        tasks.build(b, tasks.load_task("S03"))


def test_scoring(brief):
    _, key = tasks.build(brief, tasks.load_task("S03"))
    perfect = {q: k["correct"][0] for q, k in key.items() if q != "decision"}
    s = tasks.score(perfect, key, key["decision"]["reference"])
    assert (s["comprehension_pct"], s["traceability_pct"], s["decision_quality"]) == (100.0, 100.0, 2)
    wrong = dict(perfect, C3="abc", T3="99999", C2="WITHIN")
    s = tasks.score(wrong, key, key["decision"]["not_recommended"][0])
    assert s["comprehension_pct"] == 60.0 and s["traceability_pct"] == 75.0 and s["decision_quality"] == 0
    assert tasks.score(dict(perfect, C3=f" {key['C3']['correct'][0]:g} "), key, "O3")["items"]["C3"]


def test_lock_detects_changes(brief, policy):
    task = tasks.load_task("S03")
    _, key = tasks.build(brief, task)
    lock = tasks.lock_record(brief, task, key)
    assert tasks.verify_lock(lock, brief, key) == []
    assert tasks.verify_lock(None, brief, key)
    other = D.build_brief(D.snapshot_from_xml(), policy, use_aliases=False)
    _, key2 = tasks.build(other, task)
    assert tasks.verify_lock(lock, other, key2)
    forged = dict(lock, answer_key={**lock["answer_key"], "C3": {"section": "comprehension", "type": "number", "correct": [0]}})
    assert tasks.verify_lock(forged, brief, key)


# ---------------- storage
def _record(brief, key, **kw):
    r = {"schema_version": 1, "record_id": "r", "participant": "P01", "is_pilot": False, "condition": "A",
         "scenario_id": "S03", "position": 1, "design": "between", "seed": 149, "started_at": "t", "submitted_at": "t",
         "decision_time_s": 10.0, "timeout": False, "chosen_option": "O2", "answers": {},
         "scores": {"comprehension_pct": 50.0, "traceability_pct": 50.0, "decision_quality": 2, "items": {}},
         "trace_time_s": 5.0, "confidence": 3, "policy_version": brief["policy_version"], "brief_digest": "x",
         "answer_key_digest": tasks.key_digest(key), "data_source": "xml", "app_build": "test"}
    r.update(kw)
    return r


def test_storage_validates_and_blocks_duplicates(tmp_path, brief):
    _, key = tasks.build(brief, tasks.load_task("S03"))
    f = tmp_path / "raw.jsonl"
    storage.append(_record(brief, key), f)
    with pytest.raises(storage.RecordError):
        storage.append(_record(brief, key, record_id="r2"), f)
    storage.append(_record(brief, key, is_pilot=True), f)          # pilots may repeat
    for bad in ({"confidence": 9}, {"decision_time_s": -1}, {"condition": "D"}, {"chosen_option": "O7"},
                {"scores": {"comprehension_pct": 120, "traceability_pct": 0}}, {"timeout": "no"}):
        with pytest.raises(storage.RecordError):
            storage.append(_record(brief, key, participant="P02", **bad), f)
    assert len(storage.load(f)) == 2


def test_corrupt_results_file(tmp_path):
    f = tmp_path / "raw.jsonl"
    f.write_text('{"a": 1}\n{broken\n', encoding="utf-8")
    with pytest.raises(storage.RecordError):
        storage.load(f)


# ---------------- analysis
def test_analysis_without_data_writes_nothing(tmp_path, capsys):
    assert analyze.main(["--results", str(tmp_path / "none.jsonl"), "--out", str(tmp_path / "out")]) == 0
    assert not (tmp_path / "out").exists()
    assert "Chưa có bản ghi" in capsys.readouterr().out


def test_analysis_statistics_on_fixture(proto, brief):
    """Mechanics only: values below are a unit-test fixture, not experimental data."""
    _, key = tasks.build(brief, tasks.load_task("S03"))
    recs = []
    for i, (c, comp) in enumerate([("A", 20.0), ("A", 40.0), ("A", 40.0), ("B", 80.0), ("B", 100.0), ("B", 80.0)]):
        recs.append(_record(brief, key, participant=f"P{i + 1:02d}", condition=c,
                            scores={"comprehension_pct": comp, "traceability_pct": 50.0, "decision_quality": 2, "items": {"C1": True}}))
    recs.append(_record(brief, key, participant="P99", is_pilot=True))
    res = analyze.analyse(recs, proto)
    assert res["n_valid"] == 6 and res["excluded"]["pilot"] == 1 and res["meets_min_runs"]
    h1 = next(h for h in res["hypotheses"] if h["id"] == "H1")
    assert h1["cliffs_delta"] == 1.0 and h1["median_diff"] == 40.0 and h1["supported_exploratory"] is True
    assert "H1" in analyze.to_markdown(res)


def test_cliffs_delta_bounds():
    assert analyze.cliffs_delta([1, 2], [3, 4]) == -1.0
    assert analyze.cliffs_delta([1], []) is None
