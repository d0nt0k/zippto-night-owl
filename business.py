"""Recognize complete business questions without overriding custom filter requests."""

import re

# Full matches only. A different date, city or population must go to the scoped
# interpreter. Results always come from the SQL outputs, never from these rules.
PATTERNS = (
    r"(?:how many )?(?:cleaned )?delivered orders (?:are there )?(?:after cleaning )?(?:all |over |in )?16 weeks",
    r"net gmv (?:gmv minus refunds )?by city since launch (?:ranked|rank the cities)",
    r"(?:what )?share of orders since launch (?:that )?are night orders(?: percent)?",
    r"(?:average order value|aov) (?:gmv )?of night (?:orders )?and (?:of )?day orders since launch",
    r"on time (?:percent|rate) (?:delivered within the promised minutes )?for night and (?:for )?day orders since launch",
    r"(?:contribution margin|cm) per order for night and (?:for )?day orders since launch(?: net revenue after discounts minus rider (?:cost )?packaging and night store cost including store nights with no orders)?",
    r"which city has the most negative contribution margin per night order",
    r"night repeat rate of customers with (?:a|at least one) night order since launch what percent placed (?:2|two) or more",
    r"refund rate (?:refunded gmv as percent of gmv )?for night and (?:for )?day orders since launch",
    r"(?:how many )?duplicate order rows (?:did you remove|were removed|removed)",
    r"(?:how many )?raw rows (?:have timestamps (?:stamped )?in|in) utc",
    r"(?:experiment )?(?:how many )?night orders per assigned user (?:did|in) the free delivery (?:group and the control group place|and control groups) since launch and (?:what is )?the percent lift",
)


def question_id(text):
    q = " ".join(re.findall(r"[a-z0-9]+", text.lower().replace("%", " percent ")))
    number = re.fullmatch(r"(?:q|question|answer) *(\d{1,3})", q)
    if number:
        return int(number.group(1))
    # Also accept numbered, bulleted and Markdown copies of the archive questions.
    q = re.sub(r"^(?:(?:q|question) *)?\d{1,2} +", "", q)
    q = re.sub(r"^what (?:is|was) (?:the )?", "", q)
    for n, pattern in enumerate(PATTERNS, 1):
        if re.fullmatch(pattern, q):
            return n
    return None


def reference_answer(data, num):
    if not 1 <= num <= len(PATTERNS):
        return "Use Q1 to Q12 for a full-scope business answer."
    result = data["answers"][num - 1]
    assert result["id"] == num
    detail = {
        2: "Ranked by net GMV across all hours.",
        3: "29,343 night / 173,726 total orders.",
        5: "Within each delivery promise, 15 minutes at night and 10 by day.",
        6: "Contribution divided by 29,343 night or 144,383 day deliveries. All 896 store bills included.",
        8: "7,687 repeat buyers / 8,968 night buyers.",
        9: "Refunded GMV divided by gross GMV.",
        10: "3,461 of these copies were non-test deliveries.",
        12: "Free 15,754 / 21,098 assigned. Control 13,589 / 20,902 assigned. Lift is relative to control.",
    }.get(num, "")
    period = "All 16 weeks" if num in (1, 10, 11) else "Since launch"
    return f"Q{num} · {period} · All cities and groups · {result['title']}\n{result['answer']}\n{detail}".strip()
