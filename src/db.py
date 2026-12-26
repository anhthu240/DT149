"""SQL Server helper for the DT149 midterm MVP.

Connection settings are read ONLY from environment variables; nothing is
guessed or hardcoded. missing_config() tells you what still has to be set.

CLI:
    python -m src.db init     # create tables + load definitions from config/policy.json
    python -m src.db ingest   # load official Nmap XML (+ .nmap companion) from data/raw/nmap/ and compute KPIs
"""

from __future__ import annotations

import os
import re
import sys
from pathlib import Path

import pandas as pd

from src import risk_engine
from src.parsers import nmap_parser

PROJECT_ROOT = Path(__file__).resolve().parents[1]
SCHEMA_PATH = PROJECT_ROOT / "sql" / "schema.sql"

ENV_SERVER = "DT149_SQL_SERVER"            # e.g. HOST\\INSTANCE or HOST,PORT
ENV_DATABASE = "DT149_SQL_DATABASE"
ENV_AUTH = "DT149_SQL_AUTH"                # 'windows' or 'sql'
ENV_USER = "DT149_SQL_USER"                # only when auth = sql
ENV_PASSWORD = "DT149_SQL_PASSWORD"        # only when auth = sql
ENV_DRIVER = "DT149_SQL_DRIVER"            # optional; auto-detected if unset
ENV_TRUST_CERT = "DT149_SQL_TRUST_SERVER_CERTIFICATE"  # optional 'yes'/'no'


class DbConfigError(RuntimeError):
    pass


def missing_config() -> list[str]:
    missing = [v for v in (ENV_SERVER, ENV_DATABASE, ENV_AUTH) if not os.getenv(v)]
    auth = (os.getenv(ENV_AUTH) or "").lower()
    if auth and auth not in ("windows", "sql"):
        missing.append(f"{ENV_AUTH} (must be 'windows' or 'sql')")
    if auth == "sql":
        missing += [v for v in (ENV_USER, ENV_PASSWORD) if not os.getenv(v)]
    return missing


def _driver() -> str:
    import pyodbc

    if os.getenv(ENV_DRIVER):
        return os.environ[ENV_DRIVER]
    candidates = [d for d in pyodbc.drivers() if d.startswith("ODBC Driver") and "SQL Server" in d]
    if not candidates:
        raise DbConfigError(f"No 'ODBC Driver xx for SQL Server' found; set {ENV_DRIVER}.")
    return sorted(candidates)[-1]


def connect():
    import pyodbc

    missing = missing_config()
    if missing:
        raise DbConfigError("Missing SQL Server settings: " + ", ".join(missing))

    parts = [
        f"DRIVER={{{_driver()}}}",
        f"SERVER={os.environ[ENV_SERVER]}",
        f"DATABASE={os.environ[ENV_DATABASE]}",
    ]
    if os.environ[ENV_AUTH].lower() == "windows":
        parts.append("Trusted_Connection=yes")
    else:
        parts += [f"UID={os.environ[ENV_USER]}", f"PWD={os.environ[ENV_PASSWORD]}"]
    if os.getenv(ENV_TRUST_CERT):
        parts.append(f"TrustServerCertificate={os.environ[ENV_TRUST_CERT]}")
    return pyodbc.connect(";".join(parts), autocommit=False)


_WRITE_KEYWORDS = re.compile(
    r"\b(INSERT|UPDATE|DELETE|MERGE|DROP|ALTER|CREATE|TRUNCATE|EXEC|EXECUTE|GRANT|REVOKE|DENY|INTO|BACKUP|RESTORE|DBCC)\b",
    re.IGNORECASE)


class ReadOnlyViolation(RuntimeError):
    pass


def assert_read_only(sql: str) -> None:
    """Dashboard/experiment queries must be a single SELECT (or WITH ... SELECT)."""
    body = re.sub(r"--[^\n]*|/\*.*?\*/", " ", sql, flags=re.DOTALL)
    body = re.sub(r"'(?:[^']|'')*'", "''", body).strip().rstrip(";").strip()
    if not re.match(r"(?is)^(SELECT|WITH)\b", body):
        raise ReadOnlyViolation("only SELECT queries are allowed here")
    if ";" in body:
        raise ReadOnlyViolation("multiple statements are not allowed here")
    if _WRITE_KEYWORDS.search(body):
        raise ReadOnlyViolation("write keyword found in a read-only query")


def _query(conn, sql: str, params: tuple = ()) -> pd.DataFrame:
    assert_read_only(sql)
    cur = conn.cursor()
    cur.execute(sql, params)
    cols = [c[0] for c in cur.description]
    return pd.DataFrame.from_records([tuple(r) for r in cur.fetchall()], columns=cols)


# ---------- setup ----------

def apply_schema(conn) -> None:
    conn.cursor().execute(SCHEMA_PATH.read_text(encoding="utf-8"))
    conn.commit()


def sync_policy(conn, policy: dict) -> None:
    """Upsert risk / KPI / scenario / option DEFINITIONS (no measured values)."""
    cur = conn.cursor()
    r = policy["risk"]
    cur.execute(
        """MERGE dbo.risks AS t USING (SELECT ? AS risk_id) AS s ON t.risk_id = s.risk_id
           WHEN MATCHED THEN UPDATE SET title = ?, description = ?, business_impact = ?
           WHEN NOT MATCHED THEN INSERT (risk_id, title, description, business_impact) VALUES (?, ?, ?, ?);""",
        r["risk_id"], r["title"], r["description"], r["business_impact"],
        r["risk_id"], r["title"], r["description"], r["business_impact"],
    )
    for k in policy["kpis"]:
        vals = (k["name"], k["formula"], k["unit"], k["appetite_operator"], k["appetite_threshold"], policy["policy_version"])
        cur.execute(
            """MERGE dbo.kpis AS t USING (SELECT ? AS kpi_id) AS s ON t.kpi_id = s.kpi_id
               WHEN MATCHED THEN UPDATE SET name = ?, formula = ?, unit = ?, appetite_operator = ?,
                    appetite_threshold = ?, policy_version = ?
               WHEN NOT MATCHED THEN INSERT (kpi_id, name, formula, unit, appetite_operator, appetite_threshold, policy_version)
                    VALUES (?, ?, ?, ?, ?, ?, ?);""",
            k["kpi_id"], *vals, k["kpi_id"], *vals,
        )
        cur.execute(
            """IF NOT EXISTS (SELECT 1 FROM dbo.risk_kpi_mapping WHERE risk_id = ? AND kpi_id = ?)
               INSERT INTO dbo.risk_kpi_mapping (risk_id, kpi_id) VALUES (?, ?);""",
            r["risk_id"], k["kpi_id"], r["risk_id"], k["kpi_id"],
        )
    s = policy["scenario"]
    svals = (s["title"], s["phase"], s["board_role"], s["board_question"], r["risk_id"])
    cur.execute(
        """MERGE dbo.scenarios AS t USING (SELECT ? AS scenario_id) AS x ON t.scenario_id = x.scenario_id
           WHEN MATCHED THEN UPDATE SET title = ?, phase = ?, board_role = ?, board_question = ?, risk_id = ?
           WHEN NOT MATCHED THEN INSERT (scenario_id, title, phase, board_role, board_question, risk_id)
                VALUES (?, ?, ?, ?, ?, ?);""",
        s["scenario_id"], *svals, s["scenario_id"], *svals,
    )
    for o in policy["decision_options"]:
        ovals = (s["scenario_id"], r["risk_id"], o["code"], o["title"], o["description"])
        cur.execute(
            """MERGE dbo.decision_options AS t USING (SELECT ? AS option_id) AS x ON t.option_id = x.option_id
               WHEN MATCHED THEN UPDATE SET scenario_id = ?, risk_id = ?, code = ?, title = ?, description = ?
               WHEN NOT MATCHED THEN INSERT (option_id, scenario_id, risk_id, code, title, description)
                    VALUES (?, ?, ?, ?, ?, ?);""",
            o["option_id"], *ovals, o["option_id"], *ovals,
        )
    conn.commit()


# ---------- ingest real evidence ----------

def ingest_evidence(conn, ev: nmap_parser.ScanEvidence) -> int:
    """Insert one parsed Nmap file. Re-ingesting the same file (same SHA-256) is a no-op."""
    cur = conn.cursor()
    row = cur.execute("SELECT evidence_id FROM dbo.evidence_manifest WHERE sha256 = ?", ev.sha256).fetchone()
    if row:
        return row[0]

    started = ev.scan_started_at.replace(tzinfo=None) if ev.scan_started_at else None
    evidence_id = cur.execute(
        """INSERT INTO dbo.evidence_manifest
             (file_name, file_path, file_type, sha256, nmap_file_name, nmap_sha256,
              scanner, scanner_version, scan_args, scan_started_at)
           OUTPUT INSERTED.evidence_id
           VALUES (?, ?, 'nmap_xml', ?, ?, ?, ?, ?, ?, ?);""",
        ev.file_name, ev.file_path, ev.sha256, ev.nmap_file_name, ev.nmap_sha256,
        ev.scanner, ev.scanner_version, ev.scan_args, started,
    ).fetchone()[0]

    for host in ev.hosts:
        cur.execute(
            """IF NOT EXISTS (SELECT 1 FROM dbo.assets WHERE ip_address = ?)
               INSERT INTO dbo.assets (ip_address, hostname, mac_address, first_seen_evidence_id) VALUES (?, ?, ?, ?);""",
            host.ip_address, host.ip_address, host.hostname, host.mac_address, evidence_id,
        )
        asset_id = cur.execute("SELECT asset_id FROM dbo.assets WHERE ip_address = ?", host.ip_address).fetchone()[0]
        for p in host.ports:
            if p.state != "open":
                continue
            cur.execute(
                """INSERT INTO dbo.technical_findings
                     (evidence_id, asset_id, protocol, port, state, service_name, product, version)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?);""",
                evidence_id, asset_id, p.protocol, p.port, p.state, p.service_name, p.product, p.version,
            )
    conn.commit()
    return evidence_id


def store_evaluation(conn, evidence_id: int, results: list[risk_engine.KpiResult],
                     risk_status: str, policy: dict) -> None:
    cur = conn.cursor()
    for res in results:
        cur.execute(
            """UPDATE dbo.kpis SET current_value = ?, status = ?, computed_at = SYSUTCDATETIME(),
                      computed_from_evidence_id = ?, policy_version = ? WHERE kpi_id = ?;""",
            res.value, res.status, evidence_id, policy["policy_version"], res.kpi_id,
        )
        cur.execute("DELETE FROM dbo.kpi_finding_mapping WHERE kpi_id = ?;", res.kpi_id)
        for finding, reason in res.contributing:
            cur.execute(
                """INSERT INTO dbo.kpi_finding_mapping (kpi_id, finding_id, reason)
                   SELECT ?, f.finding_id, ? FROM dbo.technical_findings f
                   JOIN dbo.assets a ON a.asset_id = f.asset_id
                   WHERE f.evidence_id = ? AND a.ip_address = ? AND f.protocol = ? AND f.port = ?;""",
                res.kpi_id, reason, evidence_id, finding.ip_address, finding.protocol, finding.port,
            )
    cur.execute(
        "UPDATE dbo.risks SET appetite_status = ?, evaluated_at = SYSUTCDATETIME() WHERE risk_id = ?;",
        risk_status, policy["risk"]["risk_id"],
    )
    conn.commit()


# ---------- queries for the dashboard ----------

def fetch_evidence(conn) -> pd.DataFrame:
    return _query(conn, "SELECT * FROM dbo.evidence_manifest ORDER BY scan_started_at DESC, evidence_id DESC;")


def fetch_findings(conn) -> pd.DataFrame:
    return _query(conn, """
        SELECT f.finding_id, a.ip_address, f.protocol, f.port, f.state, f.service_name, f.product, f.version,
               e.file_name AS evidence_file
        FROM dbo.technical_findings f
        JOIN dbo.assets a ON a.asset_id = f.asset_id
        JOIN dbo.evidence_manifest e ON e.evidence_id = f.evidence_id
        ORDER BY a.ip_address, f.protocol, f.port;""")


def fetch_risks_kpis(conn) -> pd.DataFrame:
    return _query(conn, """
        SELECT r.risk_id, r.title AS risk_title, r.appetite_status, k.kpi_id, k.name AS kpi_name, k.unit,
               k.current_value, k.appetite_operator, k.appetite_threshold, k.status AS kpi_status, k.computed_at
        FROM dbo.risks r
        JOIN dbo.risk_kpi_mapping m ON m.risk_id = r.risk_id
        JOIN dbo.kpis k ON k.kpi_id = m.kpi_id
        ORDER BY r.risk_id, k.kpi_id;""")


def fetch_scenario(conn, scenario_id: str) -> pd.DataFrame:
    return _query(conn, "SELECT * FROM dbo.scenarios WHERE scenario_id = ?;", (scenario_id,))


def fetch_options(conn, scenario_id: str) -> pd.DataFrame:
    return _query(conn, "SELECT * FROM dbo.decision_options WHERE scenario_id = ? ORDER BY code;", (scenario_id,))


def fetch_trace(conn, option_id: str) -> pd.DataFrame:
    """Decision Option -> Risk -> KPI -> Technical Finding -> Evidence Manifest."""
    return _query(conn, """
        SELECT o.option_id, o.title AS option_title, r.risk_id, r.title AS risk_title,
               k.kpi_id, k.name AS kpi_name, kf.reason,
               f.finding_id, a.ip_address, f.protocol, f.port, f.service_name, f.product, f.version,
               e.file_name AS evidence_file, e.sha256
        FROM dbo.decision_options o
        JOIN dbo.risks r            ON r.risk_id = o.risk_id
        JOIN dbo.risk_kpi_mapping m ON m.risk_id = r.risk_id
        JOIN dbo.kpis k             ON k.kpi_id = m.kpi_id
        JOIN dbo.kpi_finding_mapping kf ON kf.kpi_id = k.kpi_id
        JOIN dbo.technical_findings f   ON f.finding_id = kf.finding_id
        JOIN dbo.assets a               ON a.asset_id = f.asset_id
        JOIN dbo.evidence_manifest e    ON e.evidence_id = f.evidence_id
        WHERE o.option_id = ?
        ORDER BY k.kpi_id, a.ip_address, f.port;""", (option_id,))


def fetch_snapshot_frames(conn) -> dict[str, pd.DataFrame]:
    """All tables the dashboard needs, read in one pass (SELECT only) so every page shows the same state."""
    return {
        "evidence": fetch_evidence(conn),
        "findings": _query(conn, """
            SELECT f.finding_id, f.evidence_id, a.ip_address, f.protocol, f.port, f.state, f.service_name,
                   f.product, f.version, e.file_name AS evidence_file, e.sha256 AS evidence_sha256
            FROM dbo.technical_findings f
            JOIN dbo.assets a ON a.asset_id = f.asset_id
            JOIN dbo.evidence_manifest e ON e.evidence_id = f.evidence_id
            ORDER BY f.evidence_id, a.ip_address, f.protocol, f.port;"""),
        "kpis": _query(conn, """
            SELECT kpi_id, name, unit, current_value, appetite_operator, appetite_threshold, status,
                   policy_version, computed_at, computed_from_evidence_id
            FROM dbo.kpis ORDER BY kpi_id;"""),
        "risks": _query(conn, "SELECT risk_id, title, appetite_status, evaluated_at FROM dbo.risks ORDER BY risk_id;"),
        "mapping": _query(conn, "SELECT kpi_id, finding_id, reason FROM dbo.kpi_finding_mapping ORDER BY kpi_id, finding_id;"),
        "options": _query(conn, "SELECT option_id, scenario_id, risk_id, code FROM dbo.decision_options ORDER BY option_id;"),
    }


def fetch_permissions(conn) -> pd.DataFrame:
    """Effective database permissions of the current login (to check the dashboard account is read-only)."""
    return _query(conn, "SELECT permission_name FROM fn_my_permissions(NULL, 'DATABASE') ORDER BY permission_name;")


# ---------- CLI ----------

def main(argv: list[str]) -> int:
    cmd = argv[1] if len(argv) > 1 else ""
    if cmd not in ("init", "ingest"):
        print(__doc__)
        return 2
    missing = missing_config()
    if missing:
        print("[DT149] Missing SQL Server settings (environment variables): " + ", ".join(missing))
        return 1

    policy = risk_engine.load_policy()
    conn = connect()
    try:
        if cmd == "init":
            apply_schema(conn)
            sync_policy(conn, policy)
            print("[DT149] Schema ready, definitions loaded from config/policy.json.")
            return 0

        scans = nmap_parser.parse_all()
        if not scans:
            print(f"[DT149] {nmap_parser.WAITING_MESSAGE}: no {nmap_parser.OFFICIAL_PREFIX}*.xml in {nmap_parser.NMAP_RAW_DIR}")
            return 1
        ids = {ev.file_name: ingest_evidence(conn, ev) for ev in scans}
        latest = max(scans, key=lambda e: (e.scan_started_at is not None, e.scan_started_at or 0))
        results, risk_status = risk_engine.evaluate(latest.open_ports, policy)
        store_evaluation(conn, ids[latest.file_name], results, risk_status, policy)
        print(f"[DT149] Ingested {len(scans)} file(s); KPIs evaluated from {latest.file_name}.")
        for r in results:
            print(f"  {r.kpi_id}: value={r.value} status={r.status}")
        print(f"  {policy['risk']['risk_id']}: appetite_status={risk_status}")
        return 0
    finally:
        conn.close()


if __name__ == "__main__":
    sys.exit(main(sys.argv))
