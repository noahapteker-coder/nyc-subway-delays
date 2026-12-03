"""Build data.json for the dashboard from the two MTA datasets.

python3 build_data.py <subway_incidents.csv> <MTA_Service_Alerts.csv>
"""
import itertools
import json
import pathlib
import sys

import pandas as pd

CAUSES = ["Infrastructure & Equipment", "Planned ROW Work", "Police & Medical",
          "Crew Availability", "Operating Conditions", "External Factors"]

inc = pd.read_csv(sys.argv[1]).dropna(subset=["Reporting Category"])
inc["Line"] = inc["Line"].astype(str)
inc["Month"] = pd.to_datetime(inc["Month"]).dt.strftime("%Y-%m")
months = sorted(inc["Month"].unique())

by_cause = inc.pivot_table(index="Month", columns="Reporting Category", values="Incidents",
                           aggfunc="sum", fill_value=0).reindex(months)[CAUSES]
by_line = inc.pivot_table(index="Month", columns="Line", values="Incidents",
                          aggfunc="sum", fill_value=0).reindex(months, fill_value=0)
last12, prev12 = months[-12:], months[-24:-12]
line_cause = inc[inc["Month"].isin(last12)].pivot_table(
    index="Line", columns="Reporting Category", values="Incidents", aggfunc="sum", fill_value=0)[CAUSES]
line_year_cause = inc.assign(Year=inc["Month"].str[:4]).pivot_table(
    index=["Line", "Year"], columns="Reporting Category", values="Incidents", aggfunc="sum", fill_value=0)[CAUSES]

# lines affected by the same unplanned alert incident (Service Alerts dataset)
al = pd.read_csv(sys.argv[2], usecols=["Event ID", "Agency", "Status Label", "Affected"])
al = al[(al["Agency"] == "NYCT Subway") & al["Status Label"].str.contains("delays", na=False)]
al["Line"] = al["Affected"].str.split(r"\s*\|\s*")
names = ["1", "2", "3", "4", "5", "6", "7", "A", "C", "E", "B", "D", "F", "M",
         "G", "J", "Z", "L", "N", "Q", "R", "W"]
events = al.explode("Line").query("Line in @names").groupby("Event ID")["Line"].agg(set)
pairs = {n: {} for n in names}
for s in events[events.apply(len) > 1]:
    for a, b in itertools.combinations(sorted(s), 2):
        pairs[a][b] = pairs[a].get(b, 0) + 1
        pairs[b][a] = pairs[b].get(a, 0) + 1
together = {n: sorted(p.items(), key=lambda kv: -kv[1])[:4] for n, p in pairs.items()}

data = {
    "months": months,
    "causes": CAUSES,
    "system": {c: by_cause[c].astype(int).tolist() for c in CAUSES},
    "lines": {
        line: {
            "monthly": by_line[line].astype(int).tolist(),
            "last12": int(by_line.loc[last12, line].sum()),
            "prev12": int(by_line.loc[prev12, line].sum()),
            "causes12": line_cause.loc[line].astype(int).tolist(),
            "years": {y: line_year_cause.loc[(line, y)].astype(int).tolist()
                      for y in sorted(line_year_cause.loc[line].index)},
        }
        for line in by_line.columns
    },
    "together": together,
    "alerts": {"incidents": int(len(events)), "multi": int((events.apply(len) > 1).sum())},
}
out = pathlib.Path(__file__).resolve().parent / "data.json"
out.write_text(json.dumps(data, separators=(",", ":")))
print(f"wrote {out} ({out.stat().st_size/1024:.0f} KB), {months[0]} to {months[-1]}")
