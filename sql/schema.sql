CREATE TABLE incidents (
    incident_id TEXT PRIMARY KEY,
    service TEXT NOT NULL CHECK(service IN ('Accounts','Billing','Catalog','Orders','Reporting')),
    priority TEXT NOT NULL CHECK(priority IN ('P1','P2','P3','P4')),
    category TEXT NOT NULL CHECK(category IN ('Availability','Database','Integration','Performance','Access')),
    opened_at TEXT NOT NULL,
    resolved_at TEXT,
    sla_minutes INTEGER NOT NULL CHECK(sla_minutes > 0),
    CHECK(resolved_at IS NULL OR resolved_at >= opened_at)
);
CREATE INDEX incidents_service_priority ON incidents(service, priority);
CREATE INDEX incidents_opened ON incidents(opened_at);
