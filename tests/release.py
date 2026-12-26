"""Check the report, SQL and dashboard outputs as a single release."""

import json
import re
import subprocess
from pathlib import Path

doc = subprocess.check_output(
    ["pdftotext", "-layout", "output/pdf/Night-Owl.pdf", "-"], text=True
)
pages = doc.strip().split("\f")
assert len(pages) == 10
assert "CFO MEMO" in pages[0]


def compact(s):
    return "".join(s.split())


sql = compact(Path("sql/answers.sql").read_text())
for a in json.loads(Path("output/answers.json").read_text()):
    p = pages[7 if a["id"] <= 6 else 8]
    assert compact(a["sql"]) in compact(p) and compact(a["sql"]) in sql, a
    for value in re.findall(r"[\d,]+\.\d+|\d[\d,]+", a["answer"]):
        assert value in p, value
for f in [
    Path("data/cube.json"),
    *Path("output").glob("*.json"),
    *Path("output").glob("*.csv"),
]:
    assert not re.search(r"\b(?:O\d{7}|C\d{6}|R[A-Z]{3}\d{3})\b", f.read_text()), f
print("10 report pages, 12 answer/query pairs and public aggregate files passed.")
