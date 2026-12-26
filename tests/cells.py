import itertools

from model import OPTIONS, ask, get, read, split

data = read()
assert get(data, ["missing", "*", "*", "*"]) is None
n = 0
for s in itertools.product(*OPTIONS):
    m = get(data, s)
    assert (
        m
        and abs(m["Revenue"] - m["Riders"] - m["Stores"] - m["Packaging"] - m["Total"])
        < 1e-5
    )
    for dim in [0, 1, 2, 3, "hr", "store_id"]:
        rows = split(data, s, dim)
        for k in [
            "Orders",
            "GMV",
            "Total",
            "Refunds",
            "Stores",
            "RefundBaskets",
            "RefundCount",
        ]:
            assert abs(sum(r[k] for _, r in rows) - m[k]) < 1e-4, (s, dim, k)
    n += 1
s = ["*", "Night", "*", "*"]
for question, expected in [
    ("Which city has the worst night margin?", "Hyderabad -₹52.14"),
    ("Day AOV", "₹575.30"),
    ("Repeat rate", "85.72%"),
    ("orders in week 1", "3,946"),
    ("free delivery orders", "15,754"),
    ("forecast", "14,152"),
    ("day net gmv by city", "Mumbai"),
    ("week 9 orders", "Use one"),
    ("DROP TABLE raw", "Try"),
    ("Which week has the highest orders", "W1"),
]:
    answer = ask(data, s, question)
    assert expected in answer, answer
print(n, "filter combinations reconciled across 6 drill dimensions. Chat tests passed.")
