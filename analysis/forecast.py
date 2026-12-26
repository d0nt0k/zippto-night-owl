"""Short-history forecast. Each test origin sees only weeks already closed."""

import json
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import t


def forecast(db):
    y = (
        db.sql(
            "select wk,count(*) as orders from launched where band='Night' group by wk order by wk"
        )
        .df()
        .orders.to_numpy()
    )
    assert len(y) == 8
    models = {"Last week": 1, "Two-week mean": 2, "Four-week mean": 4}
    rows = []
    for name, k in models.items():
        for origin in range(4, 8):
            pred = y[origin - k : origin].mean()
            for j in range(origin, 8):
                rows.append(
                    [name, origin, j + 1, j + 1 - origin, pred, y[j], abs(pred - y[j])]
                )
    f = pd.DataFrame(
        rows,
        columns=[
            "method",
            "train_through",
            "target",
            "horizon",
            "prediction",
            "actual",
            "abs_error",
        ],
    )
    f.to_csv("output/backtest.csv", index=False)
    scores = f.groupby("method").abs_error.mean().sort_values()
    name = scores.index[0]
    level = float(y[-models[name] :].mean())
    # Stress range: Student-t prediction under an IID level model for the last four observations.
    recent = y[-4:]
    spread = float(t.ppf(0.975, 3) * recent.std(ddof=1) * np.sqrt(1 + 1 / 4))
    # Only origin 4 has four observed targets. It overlaps the model selection data.
    full = {}
    for method, group in f[f.train_through == 4].groupby("method"):
        assert group.target.tolist() == [5, 6, 7, 8]
        pred, actual = group.prediction.sum(), group.actual.sum()
        full[method] = {
            "predicted": float(pred),
            "actual": int(actual),
            "error": float(pred - actual),
            "weekly_mae": float(group.abs_error.mean()),
        }
    scenarios = (
        pd.read_csv("output/scenarios.csv").groupby("arm")[["orders", "cm4"]].sum()
    )
    from demand import planning

    info = {
        "planning": planning(db, level),
        "full_horizon": full,
        "scenarios": scenarios.to_dict(orient="index"),
        "method": name,
        "mae": scores.to_dict(),
        "weekly": y.tolist(),
        "point": level,
        "low": recent.mean() - spread,
        "high": recent.mean() + spread,
        "starts": pd.date_range("2026-11-23", periods=4, freq="7D")
        .strftime("%d %b")
        .tolist(),
    }
    Path("output/forecast.json").write_text(json.dumps(info, indent=2))
    print(info)
