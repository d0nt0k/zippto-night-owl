"""Chart values, answer scopes and arithmetic, including selected filters."""

from itertools import product
from math import isclose

from model import OPTIONS, ask, get, read

data = read()
s = ["*", "Night", "*", "*"]
plot = {}
for q, expected in [
    ("Day vs night AOV", "Day minus Night +₹100.22"),
    ("Compare Bengaluru and Mumbai orders", "Mumbai minus Bengaluru -1,097"),
    (
        "Control vs free orders per assigned user",
        "Free delivery minus Control +0.09658",
    ),
    ("Night orders week 1 versus week 8", "W8 minus W1 -408"),
    ("Compare day and night refund rate", " pp"),
    ("Order lift by week", "-0.03%"),
    ("Which city has the most repeat buyers?", "Bengaluru 2,655"),
    ("What percentage of orders were refunded by city?", "Share of orders refunded"),
    ("Which week had the most orders?", "W1 3,946"),
]:
    answer = ask(data, s, q, plot)
    assert (
        expected in answer
        and len(plot["labels"]) >= 2
        and len(plot["labels"]) == len(plot["values"])
    ), (q, answer, plot)
for q in [
    "Mumbai vs Delhi orders",
    "AOV and GMV",
    "W2 vs W12 orders",
    "Week 1 vs week 3 day vs night orders",
    "compare Bengaluru and Mumbai margin and AOV",
]:
    ask(data, s, q, plot)
    assert not plot, q
n = 0
for city, band, group in product(OPTIONS[0], OPTIONS[1], OPTIONS[3]):
    for phrase, k, den in [
        ("refund rate", "Refunds", "GMV"),
        ("discount rate", "Discount", "GMV"),
        ("repeat buyers", "Repeating", None),
        ("refunded orders percentage", "RefundCount", "Orders"),
        ("total order value", "GMV", None),
        ("net gmv per order", "Net", "Orders"),
        ("on time rate", "Timely", "Orders"),
        ("orders per assigned user", "Orders", "Assigned"),
    ]:
        ask(data, [city, band, "3", group], phrase + " by week", plot)
        assert plot["labels"] == ["W" + str(i) for i in range(1, 9)]
        for week, v in enumerate(plot["values"], 1):
            m = get(data, [city, band, str(week), group])
            expected = m[k] / m[den] if den else m[k]
            assert isclose(
                v, expected * (100 if "rate" in phrase or "percentage" in phrase else 1)
            ), (phrase, v, expected)
            n += 1
print(n, "chart values checked across 45 scopes, plus comparisons and refusals.")
