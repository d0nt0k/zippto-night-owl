"""Judge probes on unseen wording. Test paired meanings, including direction reversals."""

from model import ask, read

d = read()
default = ["*", "Night", "*", "*"]
cases = [
    (
        "Which group has higher repeat rate among assigned users?",
        "Free delivery 18.97%",
        "Control 17.63%",
    ),
    (
        "Night repeat rate among buyers by group",
        "Free delivery 88.11%",
        "Control 83.26%",
    ),
    ("How many buyers placed one order?", "exactly one order 1,281"),
    ("How many users placed exactly 1 night order?", "1,281"),
    ("How many customers bought only once?", "1,281"),
    ("Customers with at least one night order", "Buyers 8,968"),
    ("How many users had no night orders?", "33,032"),
    ("How many buyers placed two or more orders?", "7,687"),
    (
        "What was the total value of refunded orders?",
        "₹633,217.02",
        "₹378,998.28",
        "1,357",
    ),
    (
        "Which group has higher night repeat rate?",
        "Free delivery 88.11%",
        "Control 83.26%",
    ),
    ("How many orders were placed on day one?", "unsupported"),
    (
        "What was the change in night orders between week 1 and week 8?",
        "W8 minus W1 -408",
    ),
    ("What was the free vs control lift?", "+14.85%"),
    ("Which week had the highest lift?", "W1 · Both arms · Order lift +36.57%"),
    ("Which city has the highest night order lift?", "Gurugram", "21.88%"),
    ("What is the percentage of GMV lost to refunds?", "2.72%"),
    ("Night orders for all 8 weeks", "29,343"),
    ("Which city has the biggest day loss per order?", "No losses"),
    ("Which city has the most negative CM per order?", "Hyderabad -₹52.14"),
    ("Which city has the greatest repeat rate?", "Mumbai 85.96%"),
    ("Forecast weekly orders", "3,538"),
]
for word in [
    "highest",
    "biggest",
    "greatest",
    "largest",
    "maximum",
    "lowest",
    "smallest",
    "minimum",
    "least",
]:
    high = word in ("highest", "biggest", "greatest", "largest", "maximum")
    for measure, top, bottom in [
        ("loss per order", "Hyderabad -₹52.14", "Bengaluru -₹1.77"),
        ("total loss", "Gurugram -₹265,379.95", "Bengaluru -₹17,815.72"),
        ("margin per order", "Bengaluru -₹1.77", "Hyderabad -₹52.14"),
        ("total contribution", "Bengaluru -₹17,815.72", "Gurugram -₹265,379.95"),
    ]:
        cases.append((f"Which city has the {word} {measure}?", top if high else bottom))
for question, *parts in cases:
    answer = ask(d, default, question)
    assert all(p in answer for p in parts), (question, answer, parts)
print(len(cases), "additional ranking and interpretation checks passed")
