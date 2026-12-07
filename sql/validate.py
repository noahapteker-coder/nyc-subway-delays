"""Check that the SQL pipeline agrees with the pandas pipeline (docs/build_data.py).

python3 sql/validate.py

Compares monthly incident counts by cause, monthly counts by line, and the
multi-line alert totals in data/subway.db against docs/data.json.
"""
import json
import pathlib
import sqlite3
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
con = sqlite3.connect(ROOT / "data" / "subway.db")
web = json.loads((ROOT / "docs" / "data.json").read_text())
months = web["months"]
failures = []


def check(name, sql_values, pandas_values):
    ok = sql_values == pandas_values
    print(f"  {'PASS' if ok else 'FAIL'}  {name}")
    if not ok:
        failures.append(name)


# 1. Monthly incidents by cause
by_cause = {}
for month, cat, total in con.execute(
        "SELECT month, category, SUM(incidents) FROM incidents GROUP BY 1, 2"):
    by_cause[(month, cat)] = total
for cat, series in web["system"].items():
    check(f"monthly totals: {cat}", [by_cause.get((m, cat), 0) for m in months], series)

# 2. Monthly incidents by line
by_line = {}
for month, line, total in con.execute(
        "SELECT month, line, SUM(incidents) FROM incidents GROUP BY 1, 2"):
    by_line[(month, line)] = total
mismatched = [line for line, d in web["lines"].items()
              if [by_line.get((m, line), 0) for m in months] != d["monthly"]]
check(f"monthly totals for all {len(web['lines'])} lines", mismatched, [])

# 3. Multi-line alert incidents
n, multi = con.execute("""
    SELECT COUNT(*), SUM(n > 1) FROM (
      SELECT event_id, COUNT(DISTINCT line) AS n FROM subway_delay_lines GROUP BY event_id)
""").fetchone()
check("alert incidents and multi-line incidents", [n, multi],
      [web["alerts"]["incidents"], web["alerts"]["multi"]])

con.close()
if failures:
    sys.exit(f"{len(failures)} check(s) failed")
print("SQL and pandas pipelines agree.")
