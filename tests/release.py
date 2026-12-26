"""Check the report, SQL and dashboard outputs as a single release."""

import csv
import json
import re
import subprocess
from pathlib import Path

doc = subprocess.check_output(
    ["pdftotext", "-layout", "output/pdf/Night-Owl.pdf", "-"], text=True
)
pages = doc.strip().split("\f")
assert len(pages) == 12
assert "CFO MEMO" in pages[0]


def compact(s):
    return "".join(s.split())


sql = compact(Path("sql/answers.sql").read_text())
for a in json.loads(Path("output/answers.json").read_text()):
    p = pages[9 if a["id"] <= 6 else 10]
    assert compact(a["sql"]) in compact(p) and compact(a["sql"]) in sql, a
    for value in re.findall(r"[\d,]+\.\d+|\d[\d,]+", a["answer"]):
        assert value in p, value
for f in [
    Path("data/cube.json"),
    *Path("output").glob("*.json"),
    *Path("output").glob("*.csv"),
]:
    assert not re.search(r"\b(?:O\d{7}|C\d{6}|R[A-Z]{3}\d{3})\b", f.read_text()), f
print("12 report pages, 12 answer/query pairs and public aggregate files passed.")

# Ensure the clickable footer on every page matches the public dashboard.
dashboard = "https://zippto-night-owl-india.streamlit.app/"
assert dashboard in Path("README.md").read_text()
links = subprocess.check_output(
    ["pdfinfo", "-url", "output/pdf/Night-Owl.pdf"], text=True
).splitlines()[1:]
assert [int(row.split()[0]) for row in links if row.split()[-1] == dashboard] == list(
    range(1, 13)
)
print("All 12 pages link to the Streamlit dashboard.")

assert sum("CFO MEMO" in page for page in pages) == 1
for page, values in {
    1: ["₹21.52", "14.85%", "₹12.48", "1.44", "₹1.73", "88.7%", "82.7%", "0.5 point"],
    2: ["3,461", "3,702", "2,569", "102,224", "10,005"],
    3: ["AOV", "Disc.", "Fee", "Revenue", "2,060,800"],
    5: ["13,766", "172,677", "14,791", "478,507", "110.9%", "103.4%"],
    8: ["5,865", "65.40%", "85.72%", "0.0244"],
    9: ["14,152", "14,240", "14,280", "14,702", "15,063"],
    12: ["+14.85%", "-0.03%", "1,777", "21,098", "1,761", "20,902"],
}.items():
    for value in values:
        assert compact(value) in compact(pages[page - 1]), (page, value)
cube = json.loads(Path("data/cube.json").read_text())
for source in ["forecast", "cohorts", "audit"]:
    assert cube[source] == json.loads(Path(f"output/{source}.json").read_text())
for source in ["experiment", "policy", "scenarios", "habit"]:
    with Path(f"output/{source}.csv").open() as stream:
        assert cube[source] == list(csv.DictReader(stream))
print("Memo, narrative, dashboard and analysis outputs agree.")
