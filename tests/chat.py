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

# Fresh judge prompts. The benchmark defines Q9 in rupees, order incidence counts deliveries.
judge = [
    ("What percentage of orders were refunded?", "4.62%", "1,357 / 29,343"),
    ("What is the night refund rate?", "2.72%", "378,998.28"),
    ("What is the discount rate?", "2.28%", "318,078.94"),
    ("Night orders over time", "W1 3,946", "W8 3,538"),
    ("What was the free delivery lift?", "+14.85%"),
    ("What is the net GMV by city since launch?", "Night", "4,672,821.09"),
    ("Which city has the largest total loss at night?", "Gurugram"),
    ("Which city has the worst margin per night order?", "Hyderabad"),
    ("How many orders were refunded?", "1,357"),
    ("What is the lift in week 8?", "-0.03%"),
    ("What is the on-time rate by city?", "Bengaluru 80.26%", "Hyderabad 80.08%"),
    ("Which city has the most repeat buyers?", "Bengaluru 2,655"),
    ("Which city has the most refunded orders?", "Bengaluru 466"),
    ("Which city has the highest number of night orders?", "Bengaluru 10,070"),
    ("What is the total order value at night?", "13,940,154.26"),
    ("What is the average discount per order?", "10.84"),
]
for question, *parts in judge + [
    ("Which city has the highest repeat rate?", "Mumbai 85.96%"),
    ("Net GMV per order", "462.16"),
    ("Night orders per active customer", "3.27197"),
    ("Average order value", "475.08"),
    ("Variable contribution per order", "48.71"),
    ("What % of orders were on time?", "80.31%"),
    ("Night share by city", "Bengaluru"),
    ("Which city is losing the most money at night?", "Gurugram"),
    ("What is the average number of orders per buyer?", "3.27197"),
]:
    result = ask(data, default, question)
    assert all(x in result for x in parts), (question, result)
print("16 judge probes and 9 additional unit and ranking checks passed.")
assert "4,793" in ask(data, default, "Bengaluru paid forecast")
assert "4,378" in ask(data, default, "Mumbai forecast")
for q, expected in [
    ("What was the average refund?", "279.29"),
    ("What % of night orders were refunded?", "4.62%"),
    ("Which city has the worst refund rate?", "Mumbai 2.82%"),
    ("What percentage of customers ordered at night?", "21.35%"),
    ("What is the delivery fee per order?", "11.58"),
    ("How many night orders are from repeat customers?", "Try"),
    ("How many customers ordered more than once?", "7,687"),
    ("What's our night margin?", "-₹21.52"),
    (
        "Difference between control and free delivery orders per assigned user",
        "+0.09658",
    ),
]:
    result = ask(data, default, q)
    assert expected in result, (q, result)
print("Additional refund, denominator and comparison probes passed.")
