"""Eight prompts from the release review plus adversarial scope and unit cases."""

from model import ask, read

data = read()
default = ["*", "Night", "*", "*"]
cases = [
    ("What is the lift in week 8?", "-0.03%", "1,777/21,098", "1,761/20,902"),
    ("Night orders per assigned user in control", "0.65013", "13,589 / 20,902"),
    ("What is the night share of orders?", "16.89%", "29,343 / 173,726"),
    ("Night margin in Delhi?", "Supported cities"),
    ("Which city has the biggest night loss per order?", "Hyderabad -₹52.14"),
    ("How many orders were refunded?", "Refunded orders 1,357"),
    ("Which city has the worst night margin?", "Hyderabad -₹52.14"),
    ("Night AOV in week 3", "₹473.86"),
    ("Night order lift", "+14.85%", "95% CI"),
    ("Week 9 lift", "Use one"),
    ("Night orders at 2am", "unsupported"),
    ("AOV and GMV", "Try"),
    ("Lift by week", "W1", "W8", "-0.03%"),
    ("Conversion", "8,968 / 42,000"),
    ("How many duplicate order rows did you remove?", "3,702"),
    ("How many raw rows have timestamps stamped in UTC?", "102,224"),
    ("Repeat rate", "7,687 / 8,968"),
    ("Night lift in the last two weeks", "Use one"),
]
for question, *parts in cases:
    result = ask(data, default, question)
    assert all(x in result for x in parts), (question, result)
assert "-0.03%" in ask(data, ["*", "Day", "8", "control"], "lift")
assert "14.85%" in ask(data, ["*", "Night", "8", "*"], "lift since launch")
print(len(cases) + 2, "chat regression checks passed")
for q, expected in [
    ("Paid forecast", "13,766"),
    ("Free forecast", "14,791"),
    ("Day forecast", "covers network night"),
]:
    assert expected in ask(data, default, q)
for entry in data["answers"]:
    result = ask(data, ["Mumbai", "Day", "3", "control"], f"Q{entry['id']}")
    assert entry["answer"] in result and "All cities and groups" in result
for q, expected in [
    ("Who ordered in both halves?", "+1.44 pp"),
    ("Four-week forecast", "14,152"),
    ("Most negative contribution margin per night order by city", "Hyderabad -₹52.14"),
    ("Q13", "Use Q1"),
    ("How many delivered orders are there after cleaning (all 16 weeks)?", "316,981"),
]:
    result = ask(data, default, q)
    assert expected in result, (q, result)
print("All 12 reference answers and 8 additional chat cases passed.")
