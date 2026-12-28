# Data dictionary

One record represents a fictional incident. All timestamps are naive UTC-like simulation timestamps, no local daylight savings conversion. The report is a fixed snapshot at midnight on December 1, 2026.

| Field | Type | Definition |
| --- | --- | --- |
| incident_id | TEXT | Unique synthetic identifier |
| service | TEXT | Accounts, Billing, Catalog, Orders or Reporting |
| priority | TEXT | P1 (critical) through P4 (low) |
| category | TEXT | Availability, Database, Integration, Performance or Access |
| opened_at | TEXT | ISO timestamp |
| resolved_at | nullable TEXT | ISO timestamp; missing means open at cutoff |
| sla_minutes | INTEGER | Fixed resolution target from the priority |

SLA targets: P1 60 minutes, P2 240 minutes, P3 1,440 minutes, P4 2,880 minutes. These are fictional lab targets, not industry mandates.

## Limitations

The generator intentionally makes Orders more frequent and slower so the dashboard has a pattern to investigate. Correlations in generated data do not establish causes. The SLA clock counts calendar minutes continuously (no paused states, business hours or separate response targets). There is no live refresh, authentication or user-level access. The database contains no real company data. The dashboard is generated for this fixed five-month period; change the generator and month grouping together if extending the date range. Schema validation assumes a canonical snapshot; it is not a production ETL pipeline.
