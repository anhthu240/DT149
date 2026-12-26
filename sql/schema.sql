/*
  DT149 - Midterm MVP schema (SQL Server / T-SQL)
  Slice: S03 - Network Exposure (Nmap).

  Traceability chain supported by keys:
    decision_options.risk_id      -> risks
    risk_kpi_mapping              -> risks <-> kpis
    kpi_finding_mapping           -> kpis <-> technical_findings
    technical_findings.evidence_id -> evidence_manifest

  No data is inserted here. Evidence/findings come only from real Nmap files;
  risk/KPI/scenario/option definitions come from config/policy.json.
  Script is idempotent: tables are created only if missing.
*/

IF OBJECT_ID(N'dbo.evidence_manifest', N'U') IS NULL
CREATE TABLE dbo.evidence_manifest (
    evidence_id      INT IDENTITY(1,1) PRIMARY KEY,
    file_name        NVARCHAR(260)  NOT NULL,
    file_path        NVARCHAR(1000) NOT NULL,
    file_type        VARCHAR(20)    NOT NULL,          -- 'nmap_xml'
    sha256           CHAR(64)       NOT NULL UNIQUE,
    nmap_file_name   NVARCHAR(260)  NULL,              -- .nmap human-readable companion from the same scan
    nmap_sha256      CHAR(64)       NULL,
    scanner          VARCHAR(50)    NULL,              -- <nmaprun scanner>
    scanner_version  VARCHAR(50)    NULL,              -- <nmaprun version>
    scan_args        NVARCHAR(2000) NULL,              -- <nmaprun args>, verbatim
    scan_started_at  DATETIME2      NULL,              -- <nmaprun start>
    ingested_at      DATETIME2      NOT NULL DEFAULT SYSUTCDATETIME()
);

IF OBJECT_ID(N'dbo.assets', N'U') IS NULL
CREATE TABLE dbo.assets (
    asset_id         INT IDENTITY(1,1) PRIMARY KEY,
    ip_address       VARCHAR(45)    NOT NULL UNIQUE,   -- as reported by Nmap
    hostname         NVARCHAR(255)  NULL,
    mac_address      VARCHAR(17)    NULL,
    description      NVARCHAR(500)  NULL,              -- filled by the team, never inferred
    first_seen_evidence_id INT NULL REFERENCES dbo.evidence_manifest(evidence_id)
);

IF OBJECT_ID(N'dbo.technical_findings', N'U') IS NULL
CREATE TABLE dbo.technical_findings (
    finding_id       INT IDENTITY(1,1) PRIMARY KEY,
    evidence_id      INT NOT NULL REFERENCES dbo.evidence_manifest(evidence_id),
    asset_id         INT NOT NULL REFERENCES dbo.assets(asset_id),
    protocol         VARCHAR(10)    NOT NULL,
    port             INT            NOT NULL,
    state            VARCHAR(20)    NOT NULL,
    service_name     NVARCHAR(100)  NULL,
    product          NVARCHAR(255)  NULL,
    version          NVARCHAR(255)  NULL,
    CONSTRAINT uq_finding UNIQUE (evidence_id, asset_id, protocol, port)
);

IF OBJECT_ID(N'dbo.risks', N'U') IS NULL
CREATE TABLE dbo.risks (
    risk_id          VARCHAR(20)    PRIMARY KEY,       -- e.g. 'R-S03' (from policy)
    title            NVARCHAR(255)  NOT NULL,
    description      NVARCHAR(1000) NULL,
    business_impact  NVARCHAR(1000) NULL,
    appetite_status  VARCHAR(20)    NOT NULL DEFAULT 'UNKNOWN'
        CHECK (appetite_status IN ('UNKNOWN', 'WITHIN', 'EXCEEDED')),
    evaluated_at     DATETIME2      NULL
);

IF OBJECT_ID(N'dbo.kpis', N'U') IS NULL
CREATE TABLE dbo.kpis (
    kpi_id           VARCHAR(20)    PRIMARY KEY,       -- e.g. 'KPI-1' (from policy)
    name             NVARCHAR(255)  NOT NULL,
    formula          NVARCHAR(1000) NOT NULL,
    unit             NVARCHAR(50)   NOT NULL,
    appetite_operator VARCHAR(2)    NULL CHECK (appetite_operator IN ('<=', '<', '>=', '>', '=')),
    appetite_threshold DECIMAL(10,2) NULL,             -- NULL = threshold not yet decided by the team
    current_value    DECIMAL(10,2)  NULL,              -- NULL until computed from real evidence
    status           VARCHAR(30)    NOT NULL DEFAULT 'WAITING_FOR_EVIDENCE',
    policy_version   VARCHAR(50)    NULL,
    computed_at      DATETIME2      NULL,
    computed_from_evidence_id INT   NULL REFERENCES dbo.evidence_manifest(evidence_id)
);

IF OBJECT_ID(N'dbo.risk_kpi_mapping', N'U') IS NULL
CREATE TABLE dbo.risk_kpi_mapping (
    risk_id          VARCHAR(20) NOT NULL REFERENCES dbo.risks(risk_id),
    kpi_id           VARCHAR(20) NOT NULL REFERENCES dbo.kpis(kpi_id),
    PRIMARY KEY (risk_id, kpi_id)
);

-- KPI -> Technical Finding link (needed for traceability link L3).
IF OBJECT_ID(N'dbo.kpi_finding_mapping', N'U') IS NULL
CREATE TABLE dbo.kpi_finding_mapping (
    kpi_id           VARCHAR(20) NOT NULL REFERENCES dbo.kpis(kpi_id),
    finding_id       INT         NOT NULL REFERENCES dbo.technical_findings(finding_id),
    reason           NVARCHAR(255) NOT NULL,           -- which policy rule matched
    PRIMARY KEY (kpi_id, finding_id)
);

IF OBJECT_ID(N'dbo.scenarios', N'U') IS NULL
CREATE TABLE dbo.scenarios (
    scenario_id      VARCHAR(20)    PRIMARY KEY,       -- e.g. 'S03'
    title            NVARCHAR(255)  NOT NULL,
    phase            VARCHAR(20)    NOT NULL CHECK (phase IN ('Routine', 'Under Attack', 'Recovery')),
    board_role       NVARCHAR(100)  NOT NULL,
    board_question   NVARCHAR(1000) NOT NULL,
    risk_id          VARCHAR(20)    NOT NULL REFERENCES dbo.risks(risk_id)
);

IF OBJECT_ID(N'dbo.decision_options', N'U') IS NULL
CREATE TABLE dbo.decision_options (
    option_id        VARCHAR(20)    PRIMARY KEY,       -- e.g. 'S03-O1'
    scenario_id      VARCHAR(20)    NOT NULL REFERENCES dbo.scenarios(scenario_id),
    risk_id          VARCHAR(20)    NOT NULL REFERENCES dbo.risks(risk_id),
    code             VARCHAR(10)    NOT NULL,          -- 'O1', 'O2', 'O3'
    title            NVARCHAR(255)  NOT NULL,
    description      NVARCHAR(1000) NULL
);
