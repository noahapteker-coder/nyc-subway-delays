-- How often does one unplanned subway incident affect more than one line?
-- Uses the MTA Service Alerts: an "incident" is an alert event, counted once.
WITH lines_per_event AS (
  SELECT event_id, COUNT(DISTINCT line) AS n_lines
  FROM subway_delay_lines
  GROUP BY event_id
)
SELECT
  COUNT(*)                                                    AS incidents,
  SUM(n_lines > 1)                                            AS multi_line_incidents,
  ROUND(100.0 * SUM(n_lines > 1) / COUNT(*), 1)               AS multi_line_pct,
  ROUND(AVG(n_lines), 2)                                      AS avg_lines_per_incident
FROM lines_per_event;
