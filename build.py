"""Create a synthetic dataset, SQLite warehouse and standalone dashboard."""
from datetime import datetime, timedelta
from pathlib import Path
import csv
import json
import random
import sqlite3

ROOT = Path(__file__).resolve().parent
START = datetime(2026, 7, 1)
AS_OF = datetime(2026, 12, 1)
SERVICES = ["Accounts", "Billing", "Catalog", "Orders", "Reporting"]
PRIORITIES = ["P1", "P2", "P3", "P4"]
CATEGORIES = ["Availability", "Database", "Integration", "Performance", "Access"]
SLA = {"P1": 60, "P2": 240, "P3": 1440, "P4": 2880}
FIELDS = ["incident_id", "service", "priority", "category", "opened_at", "resolved_at", "sla_minutes"]


def timestamp(value):
    return value.isoformat(timespec="seconds", sep=" ")


def generate(n=1200, seed=42):
    rng = random.Random(seed)
    rows = []
    window = int((AS_OF - START).total_seconds() / 60)
    for i in range(n):
        service = rng.choices(SERVICES, [16, 23, 15, 30, 16])[0]
        priority = rng.choices(PRIORITIES, [5, 20, 50, 25])[0]
        weights = [10, 20, 18, 32, 20] if service == "Orders" else [10, 20, 20, 20, 30]
        category = rng.choices(CATEGORIES, weights)[0]
        opened = START + timedelta(minutes=rng.randrange(window))
        multiplier = 1.35 if service == "Orders" else 0.9
        duration = max(2, round(SLA[priority] * rng.lognormvariate(-0.75, 0.8) * multiplier))
        resolved = opened + timedelta(minutes=duration)
        # Model a small unresolved backlog as well as incidents still within SLA.
        backlog = rng.random() < (0.08 if opened >= AS_OF - timedelta(days=30) else 0.008)
        rows.append((f"INC-{i+1:05}", service, priority, category, timestamp(opened),
                     timestamp(resolved) if resolved < AS_OF and not backlog else None, SLA[priority]))
    return rows


def build_database(rows, connection):
    connection.executescript((ROOT / "sql/schema.sql").read_text())
    with connection:
        connection.executemany("INSERT INTO incidents VALUES (?,?,?,?,?,?,?)", rows)


def report(connection, service="All", priority="All"):
    connection.row_factory = sqlite3.Row
    params = {"as_of": timestamp(AS_OF), "service": service, "priority": priority}
    metrics = dict(connection.execute((ROOT / "sql/metrics.sql").read_text(), params).fetchone())
    where = """WHERE opened_at < :as_of AND (:service='All' OR service=:service)
              AND (:priority='All' OR priority=:priority)"""
    months = connection.execute(f"""SELECT substr(opened_at,1,7) AS month, COUNT(*) AS total,
        SUM(CASE WHEN ROUND((julianday(COALESCE(resolved_at,:as_of))-julianday(opened_at))*1440)>sla_minutes THEN 1 ELSE 0 END) AS breaches
        FROM incidents {where} GROUP BY month ORDER BY month""", params)
    monthly = {r["month"]: dict(r) for r in months}
    by_month = [monthly.get(f"2026-{month:02}", {"month":f"2026-{month:02}", "total":0, "breaches":0}) for month in range(7,12)]
    service_rows = connection.execute(f"""SELECT service AS name, COUNT(*) AS total,
        SUM(CASE WHEN ROUND((julianday(COALESCE(resolved_at,:as_of))-julianday(opened_at))*1440)>sla_minutes THEN 1 ELSE 0 END) AS breaches
        FROM incidents {where} GROUP BY service ORDER BY total DESC, name""", params)
    categories = connection.execute(f"""SELECT category AS name, COUNT(*) AS total
        FROM incidents {where} GROUP BY category ORDER BY total DESC, name""", params)
    overdue = connection.execute(f"""SELECT incident_id,service,priority,category,opened_at,sla_minutes,
         CAST(ROUND((julianday(:as_of)-julianday(opened_at))*1440) AS INTEGER) AS age_minutes
         FROM incidents {where}
         AND resolved_at IS NULL AND ROUND((julianday(:as_of)-julianday(opened_at))*1440)>sla_minutes
         ORDER BY age_minutes DESC, incident_id LIMIT 15""", params)
    return {"metrics": metrics, "monthly": by_month, "services": [dict(r) for r in service_rows],
            "categories": [dict(r) for r in categories], "overdue": [dict(r) for r in overdue]}


def build(destination=ROOT):
    destination.mkdir(parents=True, exist_ok=True)
    (destination / "data").mkdir(exist_ok=True)
    rows = generate()
    db = destination / "data/incidents.db"
    if db.exists():
        db.unlink()
    with sqlite3.connect(db) as connection:
        build_database(rows, connection)
        reports = {service+"|"+priority: report(connection, service, priority)
                   for service in ["All"]+SERVICES for priority in ["All"]+PRIORITIES}
    with (destination / "data/incidents.csv").open("w", newline="", encoding="utf8") as output:
        writer = csv.writer(output)
        writer.writerow(FIELDS)
        writer.writerows(rows)
    payload = {"as_of": timestamp(AS_OF), "services": SERVICES, "priorities": PRIORITIES, "reports": reports}
    (destination / "data/summary.json").write_text(json.dumps(payload, indent=2)+"\n", encoding="utf8")
    template = (ROOT / "dashboard.template.html").read_text(encoding="utf8")
    (destination / "dashboard.html").write_text(template.replace("__REPORT_JSON__", json.dumps(payload).replace("<", "\\u003c")), encoding="utf8")
    return reports["All|All"]["metrics"]


if __name__ == "__main__":
    print(json.dumps(build(), indent=2))
