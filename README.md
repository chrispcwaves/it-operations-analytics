# IT Operations Analytics

An end-to-end analytics case study for a fictional service desk. The project generates reproducible incident records, validates and loads them into SQLite, computes IT operations KPIs using SQL, and exports a standalone interactive dashboard.

## View the dashboard

Download or clone this repository and open **dashboard.html** in your browser. The dashboard works offline, requires no server, and includes filters for service and priority. The data are precomputed using SQLite rather than fabricated chart values.

To regenerate the dataset, SQLite database, report JSON and dashboard with Python 3.10+:

```bash
python build.py
python -m unittest discover -s tests -v
# Optional: Node.js filter smoke test
node tests/test_dashboard.cjs
```

No third-party Python packages or internet connection are required.

## Data pipeline

```mermaid
flowchart LR
    S[Seeded synthetic generator] --> C[CSV export]
    S --> W[SQLite with constraints and indexes]
    W --> Q[Parameterized KPI and breakdown queries]
    Q --> J[JSON reports: 30 filter combinations]
    J --> D[Standalone interactive dashboard]
```

| File | Purpose |
| --- | --- |
| `build.py` | Reproducible generation, loading, querying and dashboard export |
| `sql/schema.sql` | Fact table, integrity constraints and indexes |
| `sql/metrics.sql` | Parameterized KPI calculation |
| `data/incidents.csv` | 1,200 synthetic incident records |
| `data/incidents.db` | Generated SQLite database, ready for SQL exploration |
| `data/summary.json` | Aggregated reports used by dashboard |
| `dashboard.template.html` | Dashboard source (HTML, CSS and JavaScript) |
| `dashboard.html` | Generated standalone dashboard |
| `tests/` | Python regression tests and JavaScript filter smoke test |

## Results (synthetic case study)

The default seed (42) produces 1,200 incidents from July through November 2026. As of 2026-12-01 00:00:

| KPI | Value |
| --- | ---: |
| Incidents | 1,200 |
| Resolved | 1,182 |
| Open | 18 |
| Breached incidents | 224 |
| Breach rate | 18.7% |
| Overdue open | 15 |
| Mean resolution time | 15.6 hours |

**Orders** has 362 incidents, 103 SLA breaches (28.5%) and 5 overdue open incidents. Orders accounts for roughly 46% of breaches in this synthetic dataset, which makes it a logical area for further investigation. P1 incidents show a 27.5% breach rate (14 of 51). These findings illustrate a possible prioritization workflow, not performance at any actual employer.

## KPI definitions

- **Total:** incidents opened before the fixed cutoff.
- **Resolved/open:** presence/absence of a resolution timestamp (the synthetic generator only includes resolutions before the cutoff).
- **Elapsed minutes:** resolution time minus opening time, or cutoff minus opening time for open incidents.
- **SLA breach:** elapsed minutes strictly over the priority target. Breach rate uses all incidents opened; open items within SLA are not yet breached.
- **Mean time to resolve (MTTR):** arithmetic mean of elapsed time for resolved incidents only.
- **Monthly trends:** grouped by incident opening month, not resolution month.

See [data dictionary and limitations](docs/data_dictionary.md).

## Portfolio demonstration

1. Open dashboard.html and compare total incidents to breaches.
2. Filter to Orders and then P1; explain the effect on the denominators.
3. Review overdue open incidents and recurring categories.
4. Open `sql/metrics.sql` and explain the conditional aggregation and cutoff logic.
5. Run the tests and show how they reconcile the dashboard with source records.

Take a screenshot of your own browser dashboard after running it; add it to the README when you publish. For an expanded BI portfolio, import `data/incidents.csv` into Power BI and recreate these KPI definitions using measures; a Power BI file is not included.

## Dashboard Preview

Interactive IT operations dashboard analyzing 1,200
synthetic incidents, SLA compliance, resolution times,
and service performance.

![IT Operations Dashboard](docs/screenshots/analytics-dashboard.png)


## Live Demo

[Launch the Interactive IT Operations Dashboard](https://chrispcwaves.github.io/it-operations-analytics/)

