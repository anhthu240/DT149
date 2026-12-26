"""Verify `src.db init` + `src.db ingest` on an ISOLATED test database (never the real DB).

    python -m src.sync_check --server "(localdb)\\DT149Test" --database DT149_TEST_SYNC --create --drop

Guard: the database name must start with DT149_TEST; anything else is refused.
Steps: (create DB) → init → ingest → replay the legacy policy-1.0 evaluation (same state the
real DB holds before syncing, see experiments/db_snapshots/) → check it is flagged → init →
ingest → snapshot → init → ingest again → snapshot →
compare both snapshots (idempotency), compare with the brief computed straight
from the XML (same KPIs/risk/recommendation, no consistency issues) → (drop DB).
Writes experiments/db_sync_tests/<UTC>/report.json + report.md.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path

from src import db, decision, risk_engine

PROJECT_ROOT = Path(__file__).resolve().parents[1]
OUT_ROOT = PROJECT_ROOT / "experiments" / "db_sync_tests"
PREFIX = "DT149_TEST"


def _master_conn(server: str):
    import pyodbc
    return pyodbc.connect(f"DRIVER={{{db._driver()}}};SERVER={server};DATABASE=master;Trusted_Connection=yes;"
                          "TrustServerCertificate=yes", autocommit=True)


def _state(frames: dict) -> dict:
    """Comparable content of the DB (timestamps dropped)."""
    kp = frames["kpis"][["kpi_id", "current_value", "status", "policy_version", "computed_from_evidence_id"]]
    return {
        "evidence": frames["evidence"][["file_name", "sha256"]].to_dict("records"),
        "n_findings": int(len(frames["findings"])),
        "kpis": [{**r, "current_value": float(r["current_value"]) if r["current_value"] is not None else None}
                 for r in kp.to_dict("records")],
        "risks": frames["risks"][["risk_id", "appetite_status"]].to_dict("records"),
        "mapping": sorted((r["kpi_id"], int(r["finding_id"])) for r in frames["mapping"].to_dict("records")),
        "options": sorted(frames["options"]["option_id"]),
    }


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--server", required=True)
    ap.add_argument("--database", required=True)
    ap.add_argument("--create", action="store_true")
    ap.add_argument("--drop", action="store_true")
    args = ap.parse_args(argv)
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if not args.database.upper().startswith(PREFIX) or not args.database.replace("_", "").isalnum():
        print(f"[DT149] Từ chối: tên database phải bắt đầu bằng {PREFIX} (chỉ dùng DB thử nghiệm).")
        return 2

    if args.create:
        m = _master_conn(args.server)
        m.cursor().execute(f"IF DB_ID(N'{args.database}') IS NULL CREATE DATABASE [{args.database}];")
        m.close()
    os.environ.update({db.ENV_SERVER: args.server, db.ENV_DATABASE: args.database, db.ENV_AUTH: "windows",
                       db.ENV_TRUST_CERT: "yes"})
    policy = risk_engine.load_policy()
    report = {"started_at": datetime.now(timezone.utc).isoformat(timespec="seconds"), "server": args.server,
              "database": args.database, "policy_version": policy["policy_version"], "rounds": []}
    try:
        db.main(["db", "init"]), db.main(["db", "ingest"])
        from src.parsers import nmap_parser
        latest = nmap_parser.parse_all()[-1]
        legacy_results, legacy_status = risk_engine.evaluate(latest.open_ports, policy, use_aliases=False)
        legacy_policy = dict(policy, policy_version=policy["policy_history"][0]["version"])
        conn = db.connect()
        try:
            ev_id = db.ingest_evidence(conn, latest)
            db.store_evaluation(conn, ev_id, legacy_results, legacy_status, legacy_policy)
            frames = db.fetch_snapshot_frames(conn)
        finally:
            conn.close()
        legacy = _state(frames)
        report["legacy_replay"] = {"state": legacy, "consistency_issues": decision.build_brief(
            decision.snapshot_from_frames(frames), policy)["consistency"]["issues"]}
        snaps = sorted((PROJECT_ROOT / "experiments" / "db_snapshots").glob("DT149_pre_sync_*.json"))
        if snaps:
            real = json.loads(snaps[-1].read_text(encoding="utf-8"))["tables"]
            real_kpis = sorted((k["kpi_id"], float(k["current_value"]), k["status"], k["policy_version"]) for k in real["kpis"])
            test_kpis = sorted((k["kpi_id"], k["current_value"], k["status"], k["policy_version"]) for k in legacy["kpis"])
            report["legacy_matches_real_db_export"] = {"export": snaps[-1].name, "equal": real_kpis == test_kpis,
                                                      "real_mapping_rows": len(real["mapping"]),
                                                      "test_mapping_rows": len(legacy["mapping"])}
        for rnd in (1, 2):
            rc_init, rc_ingest = db.main(["db", "init"]), db.main(["db", "ingest"])
            conn = db.connect()
            try:
                frames = db.fetch_snapshot_frames(conn)
            finally:
                conn.close()
            brief = decision.build_brief(decision.snapshot_from_frames(frames), policy)
            report["rounds"].append({"round": rnd, "rc_init": rc_init, "rc_ingest": rc_ingest, "state": _state(frames),
                                     "consistency_issues": brief["consistency"]["issues"],
                                     "brief_digest": decision.brief_digest(brief)})
        xml_brief = decision.build_brief(decision.snapshot_from_xml(), policy)
        r1, r2 = report["rounds"]
        sql_kpis = {k["kpi_id"]: k["current_value"] for k in r2["state"]["kpis"]}
        xml_kpis = {k["kpi_id"]: k["value"] for k in xml_brief["interpretation"]["kpis"]}
        checks = {
            "commands_succeeded": all(r["rc_init"] == 0 and r["rc_ingest"] == 0 for r in report["rounds"]),
            "idempotent_state": r1["state"] == r2["state"],
            "no_duplicate_evidence": len(r2["state"]["evidence"]) == len({e["sha256"] for e in r2["state"]["evidence"]}),
            "db_matches_policy": not r2["consistency_issues"],
            "sql_kpis_equal_xml": sql_kpis == xml_kpis,
            "sql_risk_equals_xml": r2["state"]["risks"][0]["appetite_status"] == xml_brief["interpretation"]["appetite_status"],
            "sql_digest_equals_xml_digest": r2["brief_digest"] == decision.brief_digest(xml_brief),
            "legacy_state_flagged_before_sync": bool(report["legacy_replay"]["consistency_issues"]),
        }
        if "legacy_matches_real_db_export" in report:
            lm = report["legacy_matches_real_db_export"]
            checks["legacy_replay_equals_real_db"] = lm["equal"] and lm["real_mapping_rows"] == lm["test_mapping_rows"]
        report.update(checks=checks, xml_kpis=xml_kpis, sql_kpis=sql_kpis, passed=all(checks.values()))
    finally:
        if args.drop:
            m = _master_conn(args.server)
            m.cursor().execute(f"IF DB_ID(N'{args.database}') IS NOT NULL BEGIN "
                               f"ALTER DATABASE [{args.database}] SET SINGLE_USER WITH ROLLBACK IMMEDIATE; "
                               f"DROP DATABASE [{args.database}]; END")
            m.close()
            report["dropped"] = True

    out = OUT_ROOT / datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    out.mkdir(parents=True, exist_ok=True)
    (out / "report.json").write_text(json.dumps(report, ensure_ascii=False, indent=2, default=str), encoding="utf-8")
    md = [f"# Kiểm chứng init/ingest trên DB thử nghiệm ({report['started_at']})", "",
          f"- Server: `{args.server}` · Database: `{args.database}` (đã xóa sau khi kiểm: {report.get('dropped', False)})",
          f"- Policy: {policy['policy_version']}", "", "| Kiểm tra | Kết quả |", "|---|---|"]
    md += [f"| {k} | {'ĐẠT' if v else 'KHÔNG ĐẠT'} |" for k, v in report.get("checks", {}).items()]
    lk = {k["kpi_id"]: k["current_value"] for k in report.get("legacy_replay", {}).get("state", {}).get("kpis", [])}
    md += ["", f"- Trạng thái mô phỏng DB thật trước đồng bộ (policy 1.0): {lk}; số lệch phát hiện: "
           f"{len(report.get('legacy_replay', {}).get('consistency_issues', []))}"]
    md += [f"- KPI tính từ XML: {report.get('xml_kpis')}", f"- KPI lưu trong DB thử nghiệm: {report.get('sql_kpis')}",
           f"- Số finding trong DB: {report['rounds'][-1]['state']['n_findings'] if report['rounds'] else '—'}"]
    (out / "report.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print("\n".join(md))
    print(f"\n[DT149] Đã lưu: {out}")
    return 0 if report.get("passed") else 1


if __name__ == "__main__":
    sys.exit(main())
