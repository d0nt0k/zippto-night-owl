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
