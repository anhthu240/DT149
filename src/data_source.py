"""Choose where the dashboard reads evidence from (read-only in both cases).

DT149_DATA_SOURCE = "sqlserver" (default): SQL Server tables filled by `python -m src.db ingest`.
DT149_DATA_SOURCE = "xml": the official Nmap XML in data/raw/nmap directly (no SQL Server);
                           meant for reproducing the analysis on a machine without SQL Server.
"""

from __future__ import annotations

import os

from src import db, decision
from src.parsers import nmap_parser

ENV_SOURCE = "DT149_DATA_SOURCE"


def selected_source() -> str:
    value = (os.getenv(ENV_SOURCE) or decision.SOURCE_SQL).strip().lower()
    if value not in (decision.SOURCE_SQL, decision.SOURCE_XML):
        raise ValueError(f"{ENV_SOURCE} must be '{decision.SOURCE_SQL}' or '{decision.SOURCE_XML}', got {value!r}")
    return value


def readiness() -> dict:
    src = selected_source()
    return {
        "source": src,
        "xml_files": [p.name for p in nmap_parser.find_xml_files()],
        "db_missing": db.missing_config() if src == decision.SOURCE_SQL else [],
    }


def load_frames(source: str) -> dict:
    """Read everything once. SQL Server: SELECT only (guarded in db._query)."""
    if source == decision.SOURCE_XML:
        snap = decision.snapshot_from_xml()
        return {"evidence": snap.evidence, "findings": snap.findings}
    conn = db.connect()
    try:
        return db.fetch_snapshot_frames(conn)
    finally:
        conn.close()


def snapshot(source: str, frames: dict) -> decision.Snapshot:
    if source == decision.SOURCE_XML:
        return decision.Snapshot(decision.SOURCE_XML, frames["evidence"], frames["findings"])
    return decision.snapshot_from_frames(frames, decision.SOURCE_SQL)
