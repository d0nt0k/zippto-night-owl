"""Daily allocation, out-of-time comparisons and control stability checks."""

import numpy as np
import pandas as pd

FLAT = "Weekly level + flat city shares"
SHAPED = "Weekly level + weekday shares"


def evaluate(daily, origins, days):
    """Forecast from the preceding 28 days, freezing the last available weekly level."""
    rows = []
    for origin in origins:
        start = daily.d.min() + pd.Timedelta(weeks=origin)
        train = daily[(daily.d >= start - pd.Timedelta(days=28)) & (daily.d < start)]
        future = daily[(daily.d >= start) & (daily.d < start + pd.Timedelta(days=days))]
        assert len(train) == 112 and len(future) == days * 4
        scale = (
            train[train.d >= start - pd.Timedelta(days=7)].orders.sum()
            / train.orders.sum()
        )
        for city, r in future.groupby("city"):
            e = train[train.city == city]
            by_day = r.dow.map(e.groupby("dow").orders.sum()).to_numpy()
            for method, pred in [
                ("Flat 28-day mean", np.full(days, e.orders.mean())),
                ("Repeat last week", np.tile(e.orders.to_numpy()[-7:], days // 7)),
                ("Weekday mean", by_day / 4),
                (SHAPED, by_day * scale),
                (FLAT, np.full(days, e.orders.sum() * scale / 7)),
            ]:
                for date, p, y in zip(r.d, pred, r.orders, strict=True):
                    rows.append((origin, city, date, method, p, y, abs(p - y)))
    return pd.DataFrame(
        rows,
        columns=[
            "train_through",
            "city",
            "date",
            "method",
            "prediction",
            "actual",
            "absolute_error",
        ],
    )


def errors(frame):
    return frame.groupby("method").absolute_error.mean().sort_values().to_dict()


def planning(db, weekly):
    # Calendar ensures a missing delivery day would still enter the denominator.
    daily = db.sql("""
        with counts as (
          select city,d,count(*) as orders,count(*) filter(arm='control') as paid,
              coalesce(sum(variable_cm) filter(arm='control'),0) as v
          from launched where band='Night' group by city,d
        ), pop as (
          select city,count(*)*1.0/count(*) filter(experiment_group='control') as weight
          from users group by city
        )
        select cal.city,cal.d,coalesce(c.orders,0) as orders,
            coalesce(c.paid,0)*weight as paid,coalesce(c.v,0)*weight-9200 as cm
        from cityday cal left join counts c using(city,d)
        join pop using(city) order by city,d
    """).df()
    assert len(daily) == 224
    daily["dow"] = daily.d.dt.weekday
    daily["weekend"] = daily.dow >= 5
    split = pd.Timestamp("2026-10-26")
    early = daily[daily.d < split]
    recent = daily[daily.d >= split]
    checks = evaluate(daily, [4], 28)
    rolling = evaluate(daily, [4, 5, 6, 7], 7)
    scores, next_week = errors(checks), errors(rolling)
    # Locked to this archive. Revisit the allocation if either evaluation disagrees.
    assert min(scores, key=scores.get) == min(next_week, key=next_week.get) == FLAT
    output = []
    summary = []
    for city, r in recent.groupby("city"):
        e = early[early.city == city]
        current = weekly * r.orders.sum() / recent.orders.sum() / 7
        paid = r.paid.mean()
        profile = r.groupby("dow").paid.mean()
        for date in pd.date_range("2026-11-23", periods=28):
            output.append(
                (
                    city,
                    date,
                    date.day_name(),
                    date.weekday() >= 5,
                    current,
                    paid,
                    paid / 4,
                    profile.loc[date.weekday()],
                )
            )
        summary.append(
            {
                "city": city,
                "current": current * 28,
                "current_nightly": current,
                "paid_nightly": paid,
                "paid_early": e.paid.sum(),
                "paid_late": r.paid.sum(),
                "paid_cm_early": e.cm.sum(),
                "paid_cm_late": r.cm.sum(),
                "paid_weekday": r[~r.weekend].paid.mean(),
                "paid_weekend": r[r.weekend].paid.mean(),
                "busiest": int(profile.idxmax()),
                "peak": profile.max(),
            }
        )
    predictions = pd.DataFrame(
        output,
        columns=[
            "city",
            "date",
            "weekday",
            "weekend",
            "current",
            "all_paid",
            "paid_per_store",
            "paid_weekday_sensitivity",
        ],
    )
    cities = pd.DataFrame(summary)
    for label, frame in [
        ("daily_plan", predictions),
        ("daily_backtest", checks),
        ("daily_rolling", rolling),
        ("city_forecast", cities),
    ]:
        frame.to_csv(f"output/{label}.csv", index=False, float_format="%.12g")
    return {
        "city": summary,
        "method": FLAT,
        "city_day_mae": scores,
        "rolling_mae": next_week,
        "weekday_profile": predictions.groupby(["city", "weekday"], sort=False)
        .paid_weekday_sensitivity.mean()
        .unstack("city")
        .to_dict(),
    }
