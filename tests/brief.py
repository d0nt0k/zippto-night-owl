"""Compare pasted contest prompts with independently verified SQL outputs."""

import json
from pathlib import Path

from model import ask, read

BRIEF = [
    "How many delivered orders are there after cleaning (all 16 weeks)?",
    "Net GMV (GMV minus refunds) by city since launch, ranked.",
    "Share of orders since launch that are night orders (%).",
    "Average order value (GMV) of night and of day orders since launch.",
    "On-time % (delivered within the promised minutes) for night and day orders since launch.",
    "Contribution margin per order for night and day orders since launch (net revenue after discounts, minus rider, packaging and night store cost, including store-nights with no orders).",
    "Which city has the most negative contribution margin per night order?",
    "Night repeat rate: of customers with a night order since launch, what % placed 2 or more?",
    "Refund rate (refunded GMV as % of GMV) for night and day orders since launch.",
    "How many duplicate order rows did you remove?",
    "How many raw rows have timestamps in UTC?",
    "Experiment: night orders per assigned user in the free-delivery and control groups since launch, and the % lift.",
]
archive = Path("raw/questions.md").read_text().strip().splitlines()[-12:]
answers = json.loads(Path("output/answers.json").read_text())
data = read()
filtered = ["Mumbai", "Day", "3", "control"]
n = 0
for num, (brief, source, entry) in enumerate(
    zip(BRIEF, archive, answers, strict=True), 1
):
    for text in [
        brief,
        source,
        source.split(". ", 1)[1].replace("**", ""),
        brief.upper().replace("%", "percent"),
        f"Q{num}. {brief}",
    ]:
        assert len(text) <= 512
        graph = {}
        response = ask(data, filtered, text, graph)
        assert (
            not graph
            and response.startswith(f"Q{num} · ")
            and entry["answer"] in response
            and "All cities and groups" in response
        ), (text, response)
        n += 1
# Same concepts, but different populations or filters. No unqualified fallback to a reference answer.
for text, expected in [
    (
        "Night orders per assigned user in Mumbai for week 3",
        "Mumbai · Night · W3 · Control",
    ),
    (
        "Which city has the most negative contribution margin per night order in week 8?",
        "W8",
    ),
    ("Share of orders since launch that are night orders in Mumbai", "Mumbai"),
    ("How many delivered orders in Delhi?", "Supported cities"),
    ("Day AOV by city", "W3 · Control"),
    ("Total net GMV by city across all hours", "Full day"),
    ("Night repeat rate in week 8", "W8"),
    ("Orders placed in week 12", "Use one"),
    ("Day vs night margin per order", "Day minus Night"),
    ("Which group has the highest repeat rate?", "By group"),
]:
    result = ask(data, filtered, text)
    assert not result.startswith("Q") and expected in result, (text, result)
print(n, "whole-question variants and 10 custom-scope checks passed.")
