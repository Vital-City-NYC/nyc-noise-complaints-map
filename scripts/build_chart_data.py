#!/usr/bin/env python3
"""Write charts/chart-data.json from data/charts.json.

chart-data.json gives the "See the data" and "Download the data" buttons under these
charts on vitalcitynyc.org (vc-chart-tools) the numbers behind each chart. Each entry's
"key" lists the pages it belongs to: the card that steps through all four (all.html)
and the chart's own page. Run after build_data.py; the daily refresh does both.
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
C = json.loads((ROOT / "data" / "charts.json").read_text())
W = C["window"]["label_long"]

# Borough populations: American Community Survey 2023 one-year estimates,
# the same figures charts/by-borough.html uses for its per-1,000 view.
POP = {"Manhattan": 1597451, "Brooklyn": 2561225, "Queens": 2252196,
       "Bronx": 1356476, "Staten Island": 490687}

SRC_311 = {"name": "New York City 311 Service Requests (NYC Open Data, erm2-nwe9), complaint types beginning with “Noise”",
           "url": "https://data.cityofnewyork.us/d/erm2-nwe9"}
SRC_ACS = {"name": "Borough populations: American Community Survey 2023 one-year estimates",
           "url": "https://data.census.gov/"}

# The chart labels, as charts/by-type.html and by-time.html show them.
LABELS = {"Noise - Residential": "Residential", "Noise - Street/Sidewalk": "Street, sidewalk",
          "Noise - Commercial": "Commercial", "Noise": "Construction, equipment",
          "Noise - Vehicle": "Vehicle", "Noise - Helicopter": "Helicopter", "Noise - Park": "Park",
          "Noise - House of Worship": "House of worship"}
def label(t):
    return LABELS.get(t, t.replace("Noise - ", ""))

labels = C["bucket_labels"]
hours = ["6 a.m.–noon", "noon–6 p.m.", "6 p.m.–midnight", "midnight–6 a.m."]

out = {"charts": [
    {"key": ["all", "by-type"],
     "title": "Half of all 311 noise calls are about your neighbors",
     "subtitle": f"311 noise complaints by category, {W}",
     "tables": [{"name": "By category",
                 "rows": [["Category", "Complaints", "Share of all noise complaints"]]
                         + [[label(s["type"]),
                             s["n"], f'{s["pct"]}%'] for s in C["subtypes"]]}],
     "sources": [SRC_311]},
    {"key": ["all", "by-time"],
     "title": "Each kind of noise peaks at a different time of day",
     "subtitle": f"Share of each category's complaints filed in each block of the day, {W}",
     "tables": [{"name": "Share by time of day",
                 "rows": [["Category"] + [f"{l} ({h})" for l, h in zip(labels, hours)]]
                         + [[label(s["type"])]
                            + [f"{p}%" for p in s["bucket_pct"]] for s in C["subtypes"]]}],
     "sources": [SRC_311]},
    {"key": ["all", "by-borough"],
     "title": "The Bronx and Manhattan call 311 about noise the most, per person",
     "subtitle": f"311 noise complaints by borough, {W}",
     "tables": [{"name": "By borough",
                 "rows": [["Borough", "Complaints", "Residents", "Complaints per 1,000 residents"]]
                         + [[b["name"], b["n"], POP[b["name"]], round(b["n"] / POP[b["name"]] * 1000)]
                            for b in C["boroughs"] if b["name"] in POP]}],
     "sources": [SRC_311, SRC_ACS]},
    {"key": ["all", "by-year"],
     "title": "Noise complaints peaked in the pandemic, then eased",
     "subtitle": "311 noise complaints by year",
     "tables": [{"name": "By year",
                 "rows": [["Year", "Complaints"]]
                         + [[f'{y["year"]} (through {y["through"]})' if y["partial"] else y["year"], y["n"]]
                            for y in sorted(C["yearly"], key=lambda y: y["year"])]}],
     "sources": [SRC_311]},
]}
for ch in out["charts"]:
    for t in ch["tables"]:
        assert len(t["rows"]) > 1, f'empty table in {ch["title"]}'
(ROOT / "charts" / "chart-data.json").write_text(json.dumps(out, ensure_ascii=False, indent=1))
print("wrote charts/chart-data.json")
