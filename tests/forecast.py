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
