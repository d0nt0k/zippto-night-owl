import numpy as np
import pandas as pd

from analysis.scenarios import simulate

s = pd.read_csv("output/scenarios.csv")
paid = s[s.arm == "control"]
np.testing.assert_allclose(
    [paid.orders.sum(), paid.cm4.sum()], [13766.31552, -172676.63], atol=0.01
)
for city, three, threshold in [
    ("Gurugram", -47979.86, 0.88692932),
    ("Hyderabad", -37524.79, 0.82736358),
    ("Bengaluru", 97094.26, 0.44368773),
    ("Mumbai", 73333.76, 0.48324085),
]:
    row = paid[paid.city == city].iloc[0]
    assert abs(row.cm3 - three) < 0.01 and abs(row.threshold2 - threshold) < 1e-7
    assert (row.lo < 0 < row.hi) == (city == "Mumbai")
for _, r in s.iterrows():
    for k in (2, 3, 4):
        assert abs(simulate(r, k, 1, 0)["cm"] - r.cm4) < 0.001
        assert abs(simulate(r, k, 1, 0.6)["delta"] - (4 - k) * 64400 * 0.6) < 0.001
        assert abs(simulate(r, k)["cm"] - r[f"cm{k}"]) < 0.001
    if r.threshold2 <= 1:
        assert abs(simulate(r, 2, r.threshold2)["cm"]) < 0.001
    assert simulate(r, 2, 0, 1)["cm"] == -128800
print(s.groupby("arm")[["orders", "cm4"]].sum())
print("All eight fee/city profiles passed cost, retention and break-even checks.")

for city, cm, lo, hi, min_save in [
    ("Gurugram", 1898.13, -10540.79, 14337.05, 0.985263),
    ("Hyderabad", 11307.69, -2046.71, 24662.09, 0.912207),
]:
    x = simulate(paid[paid.city == city].iloc[0], 2, 0.9, 1)
    np.testing.assert_allclose([x["cm"], x["lo"], x["hi"]], [cm, lo, hi], atol=0.01)
    assert (
        abs(x["savings_needed"] - min_save) < 1e-6
        and x["status"] == "Break-even uncertain"
    )
statuses = set()
for _, row in s.iterrows():
    for k in [2, 3, 4]:
        for save in [0, 0.75, 1]:
            for keep in np.linspace(0, 1, 101):
                x = simulate(row, k, keep, save)
                assert x["lo"] - 1e-4 <= x["cm"] <= x["hi"] + 1e-4
                assert (
                    abs(x["hi"] - x["lo"] - (row.hi - row.lo) * (keep if k < 4 else 1))
                    < 1e-4
                )
                if k < 4 and 0 < x["savings_needed"] <= 1:
                    assert abs(simulate(row, k, keep, x["savings_needed"])["cm"]) < 1e-5
                statuses.add(x["status"])
assert len(statuses) == 3
print("7,272 conditional scenarios checked across all three decision labels.")
