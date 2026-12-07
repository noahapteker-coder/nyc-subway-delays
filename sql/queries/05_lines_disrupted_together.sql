-- Which pairs of lines are most often disrupted by the same incident?
-- Self-join on event_id, keeping each pair once (a.line < b.line).
SELECT
  a.line || '/' || b.line  AS line_pair,
  COUNT(*)                 AS shared_incidents
FROM subway_delay_lines AS a
JOIN subway_delay_lines AS b
  ON  a.event_id = b.event_id
  AND a.line < b.line
GROUP BY a.line, b.line
ORDER BY shared_incidents DESC
LIMIT 10;
