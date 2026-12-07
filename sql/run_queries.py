"""Run every query in sql/queries/ against data/subway.db and print the results.

python3 sql/run_queries.py            # all queries
python3 sql/run_queries.py 04         # only queries whose file name starts with 04
"""
import pathlib
import sqlite3
import sys

HERE = pathlib.Path(__file__).resolve().parent
DB = HERE.parent / "data" / "subway.db"


def show(cur):
    cols = [d[0] for d in cur.description]
    rows = [["" if v is None else str(v) for v in r] for r in cur.fetchall()]
    widths = [max(len(c), *(len(r[i]) for r in rows)) if rows else len(c) for i, c in enumerate(cols)]
    print("  ".join(c.ljust(w) for c, w in zip(cols, widths)))
    print("  ".join("-" * w for w in widths))
    for r in rows:
        print("  ".join(v.ljust(w) for v, w in zip(r, widths)))


def main(prefix=""):
    if not DB.exists():
        sys.exit("data/subway.db not found: run sql/load.py first")
    con = sqlite3.connect(DB)
    for path in sorted((HERE / "queries").glob(f"{prefix}*.sql")):
        sql = path.read_text()
        title = next((l[3:] for l in sql.splitlines() if l.startswith("-- ")), "")
        print(f"\n== {path.name}: {title}")
        show(con.execute(sql))
    con.close()


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "")
