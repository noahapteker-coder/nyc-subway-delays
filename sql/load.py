"""Load the two MTA CSVs into a SQLite database and build the clean tables.

python3 sql/load.py data/subway_incidents.csv data/MTA_Service_Alerts.csv

Creates data/subway.db (git-ignored). Uses only the Python standard library.
After loading, it runs data-quality checks and stops with an error if any fail.
"""
import csv
import datetime as dt
import pathlib
import re
import sqlite3
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
DB = ROOT / "data" / "subway.db"
SCHEMA = (pathlib.Path(__file__).resolve().parent / "schema.sql").read_text()
raw_ddl, transform = SCHEMA.split("-- @transform")

csv.field_size_limit(sys.maxsize)  # some alert descriptions are very long


def to_int(v):
    return int(v) if v not in ("", None) else None


def iso_time(v):
    # "08/12/2026 01:08:00 AM" -> "2026-08-12 01:08:00"
    return dt.datetime.strptime(v, "%m/%d/%Y %I:%M:%S %p").strftime("%Y-%m-%d %H:%M:%S")


def load_incidents(con, path):
    with open(path, newline="") as f:
        rows = [(r["Month"], r["Division"], r["Line"], r["Day Type"],
                 r["Reporting Category"] or None, to_int(r["Incidents"]))
                for r in csv.DictReader(f)]
    con.executemany("INSERT INTO raw_incidents VALUES (?, ?, ?, ?, ?, ?)", rows)
    return len(rows)


def load_alerts(con, path):
    alerts, routes = [], []
    with open(path, newline="") as f:
        for r in csv.DictReader(f):
            alert_id, event_id = to_int(r["Alert ID"]), to_int(r["Event ID"])
            alerts.append((alert_id, event_id, to_int(r["Update Number"]), iso_time(r["Date"]),
                           r["Agency"], r["Status Label"], r["Affected"]))
            for route in re.split(r"\s*\|\s*", r["Affected"] or ""):
                if route:
                    routes.append((alert_id, event_id, route))
    con.executemany("INSERT INTO raw_alerts VALUES (?, ?, ?, ?, ?, ?, ?)", alerts)
    con.executemany("INSERT INTO raw_alert_routes VALUES (?, ?, ?)", routes)
    return len(alerts)


# Each check is a query that should return 0 rows / a count of 0.
CHECKS = {
    "no negative incident counts":
        "SELECT COUNT(*) FROM incidents WHERE incidents < 0",
    "no missing categories after cleaning":
        "SELECT COUNT(*) FROM incidents WHERE category IS NULL",
    "exactly six reporting categories":
        "SELECT ABS(COUNT(DISTINCT category) - 6) FROM incidents",
    "one row per month/line/day type/category":
        """SELECT COUNT(*) FROM (
             SELECT month, line, day_type, category FROM incidents
             GROUP BY 1, 2, 3, 4 HAVING COUNT(*) > 1)""",
    "no gaps in the monthly series":
        """WITH m AS (SELECT DISTINCT month FROM incidents),
                n AS (SELECT month, LAG(month) OVER (ORDER BY month) AS prev FROM m)
           SELECT COUNT(*) FROM n
           WHERE prev IS NOT NULL
             AND date(prev || '-01', '+1 month') <> month || '-01'""",
    "every alert has a timestamp":
        "SELECT COUNT(*) FROM raw_alerts WHERE alert_time IS NULL",
}


def main(incidents_csv, alerts_csv):
    DB.unlink(missing_ok=True)
    con = sqlite3.connect(DB)
    con.executescript(raw_ddl)
    n_inc = load_incidents(con, incidents_csv)
    n_al = load_alerts(con, alerts_csv)
    con.executescript(transform)
    con.commit()
    print(f"loaded {n_inc:,} incident rows and {n_al:,} alert rows into {DB.relative_to(ROOT)}")

    failed = 0
    for name, q in CHECKS.items():
        bad = con.execute(q).fetchone()[0]
        print(f"  {'PASS' if bad == 0 else 'FAIL'}  {name}" + ("" if bad == 0 else f" ({bad})"))
        failed += bad != 0
    con.close()
    if failed:
        sys.exit(f"{failed} data-quality check(s) failed")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2])
