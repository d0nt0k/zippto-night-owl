import json
from pathlib import Path

import numpy as np
import pandas as pd

f = json.loads(Path("output/forecast.json").read_text())
backtest = pd.read_csv("output/backtest.csv")
assert len(backtest) == 30
for name, k in [("Last week", 1), ("Two-week mean", 2), ("Four-week mean", 4)]:
    part = backtest[backtest.method == name]
    assert len(part) == 10
    for r in part.itertuples():
        assert r.target == r.train_through + r.horizon and r.horizon > 0
        assert r.prediction == np.mean(
            f["weekly"][r.train_through - k : r.train_through]
        )
        assert r.actual == f["weekly"][r.target - 1]
    full = f["full_horizon"][name]
    assert (
        full["predicted"] == 4 * np.mean(f["weekly"][4 - k : 4])
        and full["actual"] == 14280
    )
    assert full["error"] == full["predicted"] - 14280
    assert np.isclose(f["mae"][name], (part.actual - part.prediction).abs().mean())
assert f["full_horizon"]["Last week"]["error"] == -40
assert f["point"] * 4 == 14152 and f["mae"][f["method"]] == 45.4
print(f["full_horizon"])

plan = pd.read_csv("output/daily_plan.csv", parse_dates=["date"])
cities = pd.read_csv("output/city_forecast.csv").set_index("city")
results = pd.read_csv("output/daily_backtest.csv", parse_dates=["date"])
assert (
    len(plan) == 112
    and len(results) == 560
    and not plan.duplicated(["date", "city"]).any()
)
assert results.date.max() < plan.date.min()
assert plan.date.min() == pd.Timestamp(
    "2026-11-23"
) and plan.date.max() == pd.Timestamp("2026-12-20")
assert (plan.date.dt.day_name() == plan.weekday).all() and (
    plan.weekend == (plan.date.dt.weekday >= 5)
).all()
np.testing.assert_allclose(
    plan.groupby(plan.date.dt.isocalendar().week).current.sum(), 3538
)
np.testing.assert_allclose(plan.groupby("city").all_paid.sum(), cities.paid_late)
np.testing.assert_allclose(plan.groupby("city").current.sum(), cities.current)
np.testing.assert_allclose(
    plan.groupby("city").paid_weekday_sensitivity.max(), cities.peak
)
for weekend, key in [(True, "paid_weekend"), (False, "paid_weekday")]:
    np.testing.assert_allclose(
        plan[plan.weekend == weekend].groupby("city").paid_weekday_sensitivity.mean(),
        cities[key],
    )
np.testing.assert_allclose(
    [cities.paid_early.sum(), cities.paid_late.sum()], [13542.64614, 13766.31552]
)
for name, group in results.groupby("method"):
    assert len(group) == 112 and group.actual.sum() == 14280
    np.testing.assert_allclose(
        group.absolute_error, abs(group.prediction - group.actual), atol=1e-7
    )
    assert np.isclose(group.absolute_error.mean(), f["planning"]["city_day_mae"][name])
p = f["planning"]
assert p["method"] == "Weekly level + flat city shares"
assert round(p["city_day_mae"][p["method"]], 2) == 8.79
assert round(p["rolling_mae"][p["method"]], 2) == 9.02
assert (plan.groupby("city")[["current", "all_paid"]].nunique() == 1).all().all()
np.testing.assert_allclose(plan.paid_per_store * 4, plan.all_paid)
np.testing.assert_allclose(cities.current_nightly * 28, cities.current)
np.testing.assert_allclose(cities.paid_nightly * 28, cities.paid_late)
print("112 nightly estimates matched the city, network and fee scenarios.")
