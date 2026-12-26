"""Read-only guard + optional integration test against the real SQL Server (SELECT only).

The integration test runs only when DT149_SQL_* variables are set in the environment;
it never writes: every query goes through db._query -> assert_read_only.
"""

import os

import pytest

from src import db, decision, risk_engine


@pytest.mark.parametrize("sql", [
    "SELECT 1", "  select * from dbo.kpis;", "WITH x AS (SELECT 1 AS a) SELECT a FROM x",
    "SELECT 'DROP TABLE x' AS harmless_text", "-- comment\nSELECT 1",
])
def test_select_allowed(sql):
    db.assert_read_only(sql)


@pytest.mark.parametrize("sql", [
    "DELETE FROM dbo.kpis", "UPDATE dbo.kpis SET status='x'", "INSERT INTO t VALUES (1)",
    "SELECT 1; DROP TABLE dbo.kpis", "SELECT * INTO dbo.copy FROM dbo.kpis", "EXEC sp_who",
    "MERGE dbo.kpis AS t USING x ON 1=1 WHEN MATCHED THEN DELETE;", "/* x */ TRUNCATE TABLE t",
    "WITH x AS (SELECT 1 a) DELETE FROM t", "ALTER TABLE t ADD c INT", "CREATE TABLE t (a INT)",
])
def test_write_rejected(sql):
    with pytest.raises(db.ReadOnlyViolation):
        db.assert_read_only(sql)


class _RecordingConn:
    def __init__(self):
        self.sql = []

    def cursor(self):
        conn = self

        class C:
            description = [("x",)]

            def execute(self, sql, params=()):
                conn.sql.append(sql)

            def fetchall(self):
                return []
        return C()


def test_dashboard_queries_are_select_only():
    c = _RecordingConn()
    db.fetch_snapshot_frames(c)
    db.fetch_permissions(c)
    db.fetch_trace(c, "S03-O2")
    assert len(c.sql) >= 7


def test_missing_config_reported(monkeypatch):
    for v in (db.ENV_SERVER, db.ENV_DATABASE, db.ENV_AUTH, db.ENV_USER, db.ENV_PASSWORD):
        monkeypatch.delenv(v, raising=False)
    assert set(db.missing_config()) == {db.ENV_SERVER, db.ENV_DATABASE, db.ENV_AUTH}
    monkeypatch.setenv(db.ENV_AUTH, "kerberos")
    assert any("must be" in m for m in db.missing_config())
    with pytest.raises(db.DbConfigError):
        db.connect()


@pytest.mark.skipif(bool(db.missing_config()), reason="SQL Server env vars not set")
def test_real_database_snapshot_readonly():
    conn = db.connect()
    try:
        frames = db.fetch_snapshot_frames(conn)
    finally:
        conn.close()
    assert not frames["evidence"].empty
    brief = decision.build_brief(decision.snapshot_from_frames(frames), risk_engine.load_policy())
    assert brief["status"] == decision.READY
    assert brief["scanning"]["integrity"]["status"] == "OK"
    assert brief["consistency"]["checked"]
