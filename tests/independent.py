"""Cross-check all twelve results without any DuckDB tables or SQL allocations."""

import itertools
import json
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import norm

from model import OPTIONS, ask, get, read

a = json.loads(Path("output/answers.json").read_text())


def check(i, *values):
    actual = [x for row in a[i - 1]["rows"] for x in row.values()]
    assert len(values) == len(actual)
    for x, y in zip(values, actual):
        assert x == y if isinstance(x, str) else np.isclose(x, y, atol=1e-7, rtol=0), (
            i,
            x,
            y,
        )


raw = pd.read_csv("raw/orders.csv")
check(10, raw.order_id.duplicated().sum())
check(11, (raw.source_system == "legacy_pos").sum())
d = raw.drop_duplicates("order_id").query("not is_test").copy()
ref = d.query("status=='REFUNDED'").set_index("order_id").gmv
d = d.query("status=='DELIVERED'").copy()
check(1, len(d))
t = d.created_at.where(d.source_system == "legacy_pos", d.created_at + "+05:30")
d["time"] = pd.to_datetime(t, utc=True, format="mixed").dt.tz_convert("Asia/Kolkata")
d = d[d.time >= pd.Timestamp("2026-09-28", tz="Asia/Kolkata")].copy()
d["return_amt"] = -(d.order_id + "-R").map(ref).fillna(0)
d["net"] = d.gmv - d.return_amt
d["city"] = d.customer_id.map(
    pd.read_csv("raw/customers.csv").set_index("customer_id").city
)
check(
    2,
    *[
        v
        for pair in d.groupby("city").net.sum().sort_values(ascending=False).items()
        for v in pair
    ],
)
night = d[d.time.dt.hour < 4]
day = d[d.time.dt.hour >= 4]
both = [night, day]
check(3, 100 * len(night) / len(d))
check(4, "Night", night.gmv.mean(), "Day", day.gmv.mean())
check(
    5,
    *[
        x
        for f in both
        for x in (
            ("Night" if f is night else "Day"),
            100 * (f.delivered_minutes <= f.promised_minutes).mean(),
        )
    ],
)


def cm(f, stores):
    riders = np.select(
        [f.time.dt.hour < 4, f.time.dt.hour.between(6, 21)], [58, 34], 42
    )
    return (
        (
            0.22 * (f.gmv.sum() - f.discount.sum())
            + f.delivery_fee.sum()
            - riders.sum()
            - 2300 * 56 * stores
        )
        / len(f)
    ) - 7


check(6, "Night", cm(night, 16), "Day", cm(day, 0))
check(7, *min([(k, cm(g, 4)) for k, g in night.groupby("city")], key=lambda z: z[1]))
check(8, 100 * (night.customer_id.value_counts() >= 2).mean())
check(
    9,
    "Night",
    100 * night.return_amt.sum() / night.gmv.sum(),
    "Day",
    100 * day.return_amt.sum() / day.gmv.sum(),
)
arms = (
    pd.read_csv("raw/experiment_assignment.csv")
    .set_index("customer_id")
    .experiment_group
)
rates = night.customer_id.map(arms).value_counts() / arms.value_counts()
check(
    12,
    rates.free_delivery,
    rates.control,
    100 * (rates.free_delivery / rates.control - 1),
)
print("Pandas independently matched Q1-Q12, including all city and band splits.")

# Reconstruct cross-period behavior from local dates and individual assignments.

wk = (night.time.dt.dayofyear - 271) // 7 + 1
assert wk.min() == 1 and wk.max() == 8
hist = pd.crosstab(night.customer_id, wk).reindex(arms.index, fill_value=0)
early, late = hist.loc[:, 1:4].sum(axis=1), hist.loc[:, 5:8].sum(axis=1)
dates = (
    night.time.dt.date.groupby(night.customer_id)
    .nunique()
    .reindex(arms.index, fill_value=0)
)
variable = 0.22 * (night.gmv - night.discount) + night.delivery_fee - 65
results = pd.read_csv("output/habit.csv").set_index("metric")
for label, values in {
    "Two or more nights": 100 * (dates >= 2),
    "Two or more weeks": 100 * ((hist > 0).sum(axis=1) >= 2),
    "Both halves": 100 * ((early > 0) & (late > 0)),
    "Active W5-8": 100 * (late > 0),
    "W1-4 orders/user": early,
    "W5-8 orders/user": late,
    "W8 orders/user": hist[8],
    "W8 variable CM/user": variable[wk == 8]
    .groupby(night.customer_id)
    .sum()
    .reindex(arms.index, fill_value=0),
}.items():
    c, f = (values[arms == group] for group in ("control", "free_delivery"))
    diff, se = f.mean() - c.mean(), np.hypot(c.sem(), f.sem())
    expected = [
        c.mean(),
        f.mean(),
        diff,
        diff - 1.96 * se,
        diff + 1.96 * se,
        2 * norm.sf(abs(diff / se)),
    ]
    np.testing.assert_allclose(
        results.loc[label, ["control", "free", "delta", "lo", "hi", "p"]].astype(float),
        expected,
        rtol=1e-7,
    )
print("All eight persistence measures, intervals and p-values reconciled.")

# Independent cost and KPI calculation using pandas and the raw assignment file.
orders = d.copy()
orders["band"] = np.where(orders.time.dt.hour < 4, "Night", "Day")
orders["wk"] = (orders.time.dt.dayofyear - 271) // 7 + 1
orders["arm"] = orders.customer_id.map(arms)
orders["on_time"] = orders.delivered_minutes <= orders.promised_minutes
order_count = orders.groupby(
    ["store_id", orders.time.dt.date, "band"]
).order_id.transform("size")
rider = np.select(
    [orders.time.dt.hour < 4, orders.time.dt.hour.between(6, 21)], [58, 34], 42
)
orders["cm"] = (
    0.22 * (orders.gmv - orders.discount)
    + orders.delivery_fee
    - rider
    - 7
    - np.where(orders.band == "Night", 2300 / order_count, 0)
)
cube = read()
for k in ["city", "arm", "band"]:
    orders[k] = orders[k].astype("category")
checked = 0
for s in itertools.product(*OPTIONS):
    mask = np.ones(len(orders), dtype=bool)
    for field, value in zip(["city", "band", "wk", "arm"], s):
        if value != "*":
            mask &= (orders[field] == (int(value) if field == "wk" else value)).values
    group = orders[mask]
    expected = [
        len(group),
        group.gmv.sum(),
        group.gmv.mean(),
        group.cm.mean(),
        100 * (group.customer_id.value_counts() > 1).mean(),
        100 * group.on_time.mean(),
    ]
    m = get(cube, s)
    actual = [m[k] for k in ["Orders", "GMV", "AOV", "Margin", "Repeat", "OnTime"]]
    np.testing.assert_allclose(actual, expected, rtol=0, atol=1e-5)
    assert m["Once"] == (group.customer_id.value_counts() == 1).sum()
    assert abs(m["RefundBaskets"] - group.loc[group.return_amt > 0, "gmv"].sum()) < 1e-5
    assert m["RefundCount"] == (group.return_amt > 0).sum()
    once = (group.customer_id.value_counts() == 1).sum()
    assert f"exactly one order {once:,}" in ask(
        cube, s, "How many customers ordered exactly once?"
    )
    if s[0] == "*" and s[1] == "Night":
        for phrase, values in [
            ("biggest loss per order", group.groupby("city", observed=True).cm.mean()),
            ("highest total loss", group.groupby("city", observed=True).cm.sum()),
        ]:
            reply = ask(cube, s, f"Which city recorded the {phrase}?")
            assert f"{values.idxmin()} -₹{abs(values.min()):,.2f}" in reply, reply
    checked += 1
print("Verified all six operating KPIs for", checked, "selections")

# Recreate every forecast from pandas counts, independently of the planning code.
counts = (
    night.groupby([night.time.dt.normalize().dt.tz_localize(None), "city"])
    .size()
    .unstack(fill_value=0)
)
planning = json.loads(Path("output/forecast.json").read_text())["planning"]
for file, key, weeks in [
    ("daily_backtest", "city_day_mae", 4),
    ("daily_rolling", "rolling_mae", 1),
]:
    test = pd.read_csv(f"output/{file}.csv", parse_dates=["date"])
    assert len(test) == 560 and not test.duplicated(["method", "city", "date"]).any()
    for end in [4] if weeks == 4 else [4, 5, 6, 7]:
        i = end * 7
        train = counts.iloc[i - 28 : i].to_numpy()
        actual = counts.iloc[i : i + weeks * 7]
        last = train[-7:]
        level = last.sum()
        dow = train.reshape(4, 7, 4).sum(axis=0)
        for name, prediction in {
            "Weekly level + flat city shares": train.sum(axis=0)
            / train.sum()
            * level
            / 7,
            "Weekly level + weekday shares": dow / train.sum() * level,
            "Flat 28-day mean": train.mean(axis=0),
            "Weekday mean": dow / 4,
            "Repeat last week": last,
        }.items():
            r = test[(test.train_through == end) & (test.method == name)]
            pd.testing.assert_frame_equal(
                r.pivot(index="date", columns="city", values="actual"),
                actual,
                check_names=False,
            )
            weekly_values = np.broadcast_to(prediction, (7, 4))
            np.testing.assert_allclose(
                r.pivot(index="date", columns="city", values="prediction"),
                np.tile(weekly_values, (weeks, 1)),
                atol=1e-7,
            )
    np.testing.assert_allclose(
        test.absolute_error, abs(test.actual - test.prediction), atol=1e-7
    )
    for name, score in test.groupby("method").absolute_error.mean().items():
        assert np.isclose(score, planning[key][name])
    assert min(planning[key], key=planning[key].get) == planning["method"]
recent = counts.iloc[-28:].sum()
np.testing.assert_allclose(
    pd.read_csv("output/city_forecast.csv").set_index("city").current,
    recent / recent.sum() * counts.iloc[-7:].sum().sum() * 4,
)
print(
    "Reconstructed all 1,120 city-night predictions from dated orders and matched the 28-night allocation."
)

# Fit a line with an intercept for each assigned customer, including zero buyers.
design = np.column_stack([np.ones(8), np.arange(1, 9)])
slopes = np.linalg.lstsq(design, hist.to_numpy().T, rcond=None)[0][1]
trial = pd.read_csv("output/experiment.csv").set_index("metric")
for name, values in [
    ("Weekly slope", slopes),
    ("Late minus early", (late - early).to_numpy() / 4),
]:
    control, free = [values[arms.to_numpy() == a] for a in ("control", "free_delivery")]
    delta = free.mean() - control.mean()
    se = np.sqrt(free.var(ddof=1) / len(free) + control.var(ddof=1) / len(control))
    np.testing.assert_allclose(
        trial.loc[name, ["control", "free", "delta", "lo", "hi", "p"]],
        [
            control.mean(),
            free.mean(),
            delta,
            delta - 1.96 * se,
            delta + 1.96 * se,
            2 * norm.sf(abs(delta / se)),
        ],
        rtol=1e-7,
        atol=0,
    )
    print(
        name,
        "per 1,000",
        np.round(1000 * np.array([delta, delta - 1.96 * se, delta + 1.96 * se]), 3),
    )
