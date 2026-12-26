"""Independent recomputation from the already checked user ledger."""

import json
import math
from pathlib import Path

import duckdb
import numpy as np
import pandas as pd

con = duckdb.connect()
for file in ("01_clean", "02_margin"):
    con.execute(Path("sql", file + ".sql").read_text())
arms = con.sql("""select u.customer_id,u.city,experiment_group as arm,
 count(*) filter(band='Day') as daytime, count(*) filter(band='Night') as n,
 count(*) filter(band='Night' and wk>=5) as recent,
 coalesce(sum(variable_cm) filter(band='Night' and wk>=5),0) recent_cm,
 coalesce(sum(variable_cm) filter(band='Night'),0) night_cm,
 coalesce(sum(variable_cm),0) all_cm from users u left join launched l using(customer_id)
 group by all""").df()
paid = arms[arms.arm == "control"]
cities = arms.groupby("city").size()
rate = paid.groupby("city")[["recent", "recent_cm"]].mean().mul(cities, axis=0).sum()
unit = rate.recent_cm / rate.recent
for r in pd.read_csv("output/payback.csv").itertuples():
    metric = "night_cm" if r.scope == "Night" else "all_cm"
    diff = paid[metric].mean() - arms[arms.arm == "free_delivery"][metric].mean()
    assert abs(diff - r.loss_per_user) < 1e-6
    assert abs(unit * r.factor - r.unit_cm) < 1e-7
    for size, target in [(21098, r.treated_target), (42000, r.rollout_target)]:
        assert math.ceil(diff * size / (unit * r.factor)) == target
c = json.loads(Path("output/cohorts.json").read_text())
a, b = arms[arms.n > 0].daytime, arms[arms.n == 0].daytime
delta = a.mean() - b.mean()
half = 1.96 * np.hypot(a.sem(), b.sem())
np.testing.assert_allclose(
    [c["raw_day_diff"], c["raw_day_lo"], c["raw_day_hi"]],
    [delta, delta - half, delta + half],
    atol=0.00001,
)
print("All 12 payback thresholds and the raw daytime comparison passed.")
# A separate operating result over four weeks under paid service at all 16 sites.
scenario = json.loads(Path("output/forecast.json").read_text())["scenarios"]["control"]
assert abs(rate.recent_cm - 16 * 28 * 2300 - scenario["cm4"]) < 1e-6
assert round(scenario["cm4"]) == -172677
print("Paid 28-night operating deficit independently matched after all 448 bills.")
