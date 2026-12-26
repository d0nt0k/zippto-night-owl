"""Check the design against matched-date diagnostics and simulate the paired t decision."""

import numpy as np
import pandas as pd
from scipy.stats import t

from analysis.pilot import service_power

data = pd.read_csv("output/pilot.csv")
assert len(data) == 4
np.testing.assert_allclose(
    data.margin14, [2.383520, 1.071565, 3.432511, 0.848114], atol=1e-5
)
rng = np.random.default_rng(73891)
for r in data.itertuples():
    assert r.pairs_observed == 28 and r.weeks90 * 7 == 2 * r.pairs90
    assert r.power_at_target >= 0.9 > service_power(r.pairs90 - 7, r.sd, r.limit)
    # Independent Monte Carlo using the sample mean and residual sum of squares.
    for n, p in [(14, r.power14), (r.pairs90, r.power_at_target)]:
        means = rng.normal(0, r.sd / np.sqrt(n), 100000)
        se = r.sd * np.sqrt(rng.chisquare(n - 1, len(means)) / (n * (n - 1)))
        upper = means + t.ppf(0.95, n - 1) * se
        assert abs((upper < r.limit).mean() - p) < 0.007
        assert abs((upper < 0).mean() - 0.05) < 0.004
print(
    "Pilot margins, minimum balanced sample sizes and 8 simulated decision probabilities passed."
)
