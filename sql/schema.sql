-- Schema for the SQLite version of the project.
-- load.py fills the raw_* tables straight from the CSVs, then runs this file's
-- transform section to build clean tables that the analysis queries use.

-- ---------------------------------------------------------------------------
-- Raw layer: one row per CSV row, columns renamed to snake_case, nothing dropped
-- ---------------------------------------------------------------------------
DROP TABLE IF EXISTS raw_incidents;
CREATE TABLE raw_incidents (
  month              TEXT,     -- first day of the month, e.g. 2020-01-01
  division           TEXT,     -- A DIVISION (numbered lines) or B DIVISION (lettered lines)
  line               TEXT,
  day_type           TEXT,     -- 1 = weekday, 2 = weekend
  reporting_category TEXT,     -- NULL on placeholder rows
  incidents          INTEGER
);

DROP TABLE IF EXISTS raw_alerts;
CREATE TABLE raw_alerts (
  alert_id      INTEGER,
  event_id      INTEGER,     -- one event can have several alert updates
  update_number INTEGER,
  alert_time    TEXT,        -- converted to ISO 8601 by load.py
  agency        TEXT,        -- NYCT Subway, NYCT Bus, LIRR, MNR, ...
  status_label  TEXT,        -- delays, some-delays, planned-work, ...
  affected      TEXT         -- pipe-separated list, e.g. "2 | 3"
);

-- One row per (alert, affected route), split out of raw_alerts.affected by load.py
DROP TABLE IF EXISTS raw_alert_routes;
CREATE TABLE raw_alert_routes (
  alert_id INTEGER,
  event_id INTEGER,
  route    TEXT
);

-- ---------------------------------------------------------------------------
-- Transform layer (load.py runs everything below this marker after loading)
-- ---------------------------------------------------------------------------
-- @transform

-- Clean incidents: drop placeholder rows with no category, add year and month keys
DROP TABLE IF EXISTS incidents;
CREATE TABLE incidents AS
SELECT
  substr(month, 1, 7)   AS month,      -- 2020-01
  substr(month, 1, 4)   AS year,       -- 2020
  division,
  line,
  CASE day_type WHEN '1' THEN 'weekday' WHEN '2' THEN 'weekend' ELSE day_type END AS day_type,
  reporting_category    AS category,
  incidents
FROM raw_incidents
WHERE reporting_category IS NOT NULL;

CREATE INDEX idx_incidents_month    ON incidents (month);
CREATE INDEX idx_incidents_line     ON incidents (line, year);
CREATE INDEX idx_incidents_category ON incidents (category, year);

-- Unplanned subway delay alerts, one row per (event, subway line) affected.
-- Mirrors the filter in docs/build_data.py: NYCT Subway, status label containing
-- "delays" (case-sensitive), and only real subway line names.
DROP TABLE IF EXISTS subway_delay_lines;
CREATE TABLE subway_delay_lines AS
SELECT DISTINCT
  r.event_id,
  r.route AS line
FROM raw_alert_routes AS r
JOIN raw_alerts       AS a ON a.alert_id = r.alert_id
WHERE a.agency = 'NYCT Subway'
  AND instr(a.status_label, 'delays') > 0
  AND r.route IN ('1','2','3','4','5','6','7','A','C','E','B','D','F','M',
                  'G','J','Z','L','N','Q','R','W');

CREATE INDEX idx_sdl_event ON subway_delay_lines (event_id);
