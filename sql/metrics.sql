-- As-of date is exclusive: all incidents and resolutions are measured as of this timestamp.
-- Open incidents are excluded from resolved MTTR, but overdue open incidents count as SLA breaches.
WITH base AS (
  SELECT *,
    CAST(ROUND((julianday(COALESCE(resolved_at, :as_of)) - julianday(opened_at)) * 1440) AS INTEGER) AS elapsed_minutes
  FROM incidents
  WHERE opened_at < :as_of
    AND (:service = 'All' OR service = :service)
    AND (:priority = 'All' OR priority = :priority)
),
classified AS (
  SELECT *,
    CASE WHEN elapsed_minutes > sla_minutes THEN 1 ELSE 0 END AS breached,
    CASE WHEN resolved_at IS NOT NULL THEN 1 ELSE 0 END AS resolved
  FROM base
)
SELECT COUNT(*) AS total,
  COALESCE(SUM(resolved),0) AS resolved,
  COUNT(*) - COALESCE(SUM(resolved),0) AS open,
  COALESCE(SUM(breached),0) AS breaches,
  COALESCE(SUM(CASE WHEN resolved=0 AND breached=1 THEN 1 ELSE 0 END),0) AS overdue_open,
  ROUND(AVG(CASE WHEN resolved=1 THEN elapsed_minutes END),1) AS mttr_minutes,
  ROUND(100.0 * SUM(breached) / NULLIF(COUNT(*),0),1) AS breach_pct
FROM classified;
