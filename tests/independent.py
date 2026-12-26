"""Cross-check all twelve results without any DuckDB tables or SQL allocations."""

import json
from pathlib import Path

import numpy as np
import pandas as pd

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
