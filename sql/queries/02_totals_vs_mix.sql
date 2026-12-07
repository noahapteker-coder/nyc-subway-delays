-- Total incidents per month stayed roughly flat after 2022 while the mix of causes shifted.
-- One row per year: monthly average of all incidents, plus the share of three key causes.
WITH yearly AS (
  SELECT
    year,
    COUNT(DISTINCT month)                                                  AS n_months,
    SUM(incidents)                                                         AS total,
    SUM(CASE WHEN category = 'Infrastructure & Equipment' THEN incidents END) AS equipment,
    SUM(CASE WHEN category = 'Crew Availability'          THEN incidents END) AS crew,
    SUM(CASE WHEN category = 'Operating Conditions'       THEN incidents END) AS operating
  FROM incidents
  GROUP BY year
)
SELECT
  year,
  n_months,
  CAST(ROUND(1.0 * total / n_months) AS INTEGER) AS avg_incidents_per_month,
  ROUND(100.0 * equipment / total, 1)    AS equipment_pct,
  ROUND(100.0 * crew / total, 1)         AS crew_pct,
  ROUND(100.0 * operating / total, 1)    AS operating_pct
FROM yearly
ORDER BY year;
