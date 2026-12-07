-- Does the systemwide rise in equipment problems hold on individual lines?
-- Infrastructure & Equipment share of each line's incidents, first year vs. latest year,
-- for the ten lines with the most incidents since 2020.
WITH line_year AS (
  SELECT
    line,
    year,
    SUM(incidents) AS total,
    SUM(CASE WHEN category = 'Infrastructure & Equipment' THEN incidents ELSE 0 END) AS equipment
  FROM incidents
  GROUP BY line, year
),
top_lines AS (
  SELECT line
  FROM line_year
  GROUP BY line
  ORDER BY SUM(total) DESC
  LIMIT 10
),
bounds AS (
  SELECT MIN(year) AS first_year, MAX(year) AS last_year FROM incidents
)
SELECT
  l.line,
  ROUND(100.0 * MAX(CASE WHEN l.year = b.first_year THEN 1.0 * l.equipment / l.total END), 1) AS equipment_pct_first,
  ROUND(100.0 * MAX(CASE WHEN l.year = b.last_year  THEN 1.0 * l.equipment / l.total END), 1) AS equipment_pct_last,
  ROUND(100.0 * (MAX(CASE WHEN l.year = b.last_year  THEN 1.0 * l.equipment / l.total END)
               - MAX(CASE WHEN l.year = b.first_year THEN 1.0 * l.equipment / l.total END)), 1) AS change_pts
FROM line_year AS l
JOIN top_lines USING (line)
CROSS JOIN bounds AS b
GROUP BY l.line
ORDER BY change_pts DESC;
