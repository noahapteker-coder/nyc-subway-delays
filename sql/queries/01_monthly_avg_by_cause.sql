-- Average incidents per month in each year, by cause, with each cause's share of the year.
-- Monthly averages (not yearly totals) so the partial year 2026 compares fairly.
WITH months_per_year AS (
  SELECT year, COUNT(DISTINCT month) AS n_months
  FROM incidents
  GROUP BY year
),
by_cause AS (
  SELECT year, category, SUM(incidents) AS total
  FROM incidents
  GROUP BY year, category
)
SELECT
  c.year,
  c.category,
  CAST(ROUND(1.0 * c.total / m.n_months) AS INTEGER)                                  AS avg_per_month,
  ROUND(100.0 * c.total / SUM(c.total) OVER (PARTITION BY c.year), 1) AS pct_of_year
FROM by_cause AS c
JOIN months_per_year AS m USING (year)
ORDER BY c.year, avg_per_month DESC;
