# How Have the Causes of NYC Subway Delays Changed Since 2020?

A STAT 5702 (Exploratory Data Analysis and Visualization) final project that uses the MTA's own open data to show what causes New York City subway delays, how that has changed since 2020, and how one disruption can affect several lines at once.

The project has two main parts:

- **The website** ([`docs/`](docs/)): an interactive subway station where each train opens its line's delay record, plus a dashboard of incidents by cause and by line. It can be served with GitHub Pages.
- **The report** ([`report/final-report.pdf`](report/final-report.pdf)): the full write-up of our research questions, figures, findings and limitations.

The notebook in `notebooks/` is a working sandbox where we explored the data and drafted figures.

## Main findings

- **Totals held steady, but the causes changed.** Incidents stayed near 5,800 to 6,500 a month from 2022 to 2026, while operating-condition incidents fell 46%, planned track work rose 35%, and infrastructure and equipment incidents rose 18%.
- **Crew shortages were a one-year shock.** Crew availability made up 35% of incidents in 2021 and 7 to 10% from 2022 on.
- **Equipment and infrastructure problems keep growing,** from about 820 incidents a month in 2020 to about 1,480 in 2026 (18% to 25% of all incidents), even as overall incidents fell in 2025.
- **Lines that share track are disrupted together.** 42% of unplanned incidents in the MTA's service alerts affected more than one line, led by the 2/3, 4/5 and A/C pairs.

## Data

| Dataset | Source | In this repo |
|---|---|---|
| MTA Subway Delay-Causing Incidents: Beginning 2020 | [data.ny.gov/d/g937-7k7c](https://data.ny.gov/d/g937-7k7c) | `data/subway_incidents.csv` |
| MTA Service Alerts: Beginning April 2020 | [data.ny.gov/d/7kct-peq7](https://data.ny.gov/d/7kct-peq7) | Not included (about 140 MB, over GitHub's file limit). Download it and save it as `data/MTA_Service_Alerts.csv`. |

Both are published by the Metropolitan Transportation Authority on the New York State Open Data portal. The incidents data runs from January 2020 to October 2026; the service alerts from April 2020 to August 2026.

## Repository layout

```
data/        incident counts (the service alerts CSV is downloaded separately)
docs/        the website: index.html, data.json, and build_data.py
notebooks/   sandbox notebook for exploring the data and drafting figures
report/      project proposal and final report
sql/         SQLite version of the pipeline: schema, loader, data checks, analysis queries
```

## The sandbox notebook

`notebooks/exploration.ipynb` is where we explored the data and drafted figures before adding them to the report and website. It was written in Google Colab and reads `/content/subway_incidents.csv` and `/content/MTA_Service_Alerts.csv`. Upload both files to Colab, or change those paths to `data/...` to run it locally.

## Reproducing the website data

`docs/build_data.py` rebuilds `docs/data.json` from the two datasets:

```bash
python3 docs/build_data.py data/subway_incidents.csv data/MTA_Service_Alerts.csv
```

It needs Python 3 with pandas. To view the site locally, serve the folder rather than opening the file directly, because the page loads `data.json`:

```bash
python3 -m http.server 8000 --directory docs
```

Then open http://localhost:8000.

## SQL version of the analysis

The `sql/` folder rebuilds the analysis in SQLite, using only the Python standard library.

```bash
python3 sql/load.py data/subway_incidents.csv data/MTA_Service_Alerts.csv
python3 sql/validate.py
python3 sql/run_queries.py
```

- **`schema.sql`** defines two layers. The raw tables hold the CSVs as loaded; the clean tables drop placeholder rows, add year and month keys, and split each service alert into one row per affected subway line.
- **`load.py`** builds `data/subway.db` (about 5 seconds) and runs data-quality checks: no negative or missing values, one row per month, line, day type and category, and no gaps in the monthly series.
- **`validate.py`** checks that the SQL results match the pandas pipeline's `docs/data.json` exactly: monthly totals for every cause and every line, and the multi-line alert counts.
- **`queries/`** holds the main findings as SQL, using CTEs, window functions and a self-join:

| Query | Question |
|---|---|
| `01_monthly_avg_by_cause.sql` | Average incidents per month by cause and year, with each cause's share |
| `02_totals_vs_mix.sql` | Totals stayed flat while equipment, crew and operating shares shifted |
| `03_equipment_share_by_line.sql` | Does the rise in equipment problems hold on individual lines? |
| `04_multi_line_incidents.sql` | How often one incident affects more than one line (about 42%) |
| `05_lines_disrupted_together.sql` | Which line pairs are disrupted together most often |

## Limitations

- The incidents data counts delay-causing incidents, not how long delays lasted or how many riders were affected.
- Counts are not adjusted for how much service each line runs, so long, busy lines naturally record more incidents.
- 2020 and 2021 were shaped by the pandemic, and the MTA changed its delay methodology in 2024.
- The MTA reports the J and Z together and counts the W with the N.
- Service alerts show which lines were affected by the same incident, not that a delay on one line caused delays on another.

## AI assistance

We used an AI assistant to help write code for our charts, build the website, and draft explanations. We chose the research questions and visuals, checked the outputs against the data, and wrote the interpretations.
