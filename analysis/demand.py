"""Daily allocation, out-of-time comparisons and control stability checks."""

import numpy as np
import pandas as pd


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
    # A genuine 28-day forecast from the end of W4, preserving weekday alignment.
    # Same inputs are used in model comparison, hence not independent validation.
    tests = []
    output = []
    summary = []
    for city, r in recent.groupby("city"):
        e = early[early.city == city]
        actual = r.orders.to_numpy()
        w4 = daily[daily.d.between("2026-10-19", "2026-10-25")].orders.sum()
        for method, pred in [
            ("Flat 28-day mean", np.full(28, e.orders.mean())),
            ("Repeat last week", np.tile(e.orders.to_numpy()[-7:], 4)),
            ("Weekday mean", r.dow.map(e.groupby("dow").orders.mean()).to_numpy()),
            (
                "Weekly level + weekday shares",
                r.dow.map(e.groupby("dow").orders.sum()).to_numpy()
                * w4
                / early.orders.sum(),
            ),
        ]:
            for date, p, y in zip(r.d, pred, actual, strict=True):
                tests.append((city, date, method, p, y, abs(p - y)))
        # Reconcile shares exactly to the selected network level. Paid demand is independent.
        weekday = r.groupby("dow")[["orders", "paid"]].sum()
        weekday["current"] = weekday.orders * weekly / recent.orders.sum()
        weekday["all_paid"] = weekday.paid / 4
        for date in pd.date_range("2026-11-23", periods=28):
            row = weekday.loc[date.weekday()]
            output.append(
                (
                    city,
                    date,
                    date.day_name(),
                    date.weekday() >= 5,
                    row.current,
                    row.all_paid,
                    row.all_paid / 4,
                )
            )
        summary.append(
            {
                "city": city,
                "current": weekday.current.sum() * 4,
                "paid_early": e.paid.sum(),
                "paid_late": r.paid.sum(),
                "paid_cm_early": e.cm.sum(),
                "paid_cm_late": r.cm.sum(),
                "paid_weekday": r[~r.weekend].paid.mean(),
                "paid_weekend": r[r.weekend].paid.mean(),
                "busiest": int(weekday.all_paid.idxmax()),
                "peak": weekday.all_paid.max(),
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
        ],
    )
    checks = pd.DataFrame(
        tests,
        columns=["city", "date", "method", "prediction", "actual", "absolute_error"],
    )
    cities = pd.DataFrame(summary)
    for label, frame in [
        ("daily_plan", predictions),
        ("daily_backtest", checks),
        ("city_forecast", cities),
    ]:
        frame.to_csv(f"output/{label}.csv", index=False, float_format="%.12g")
    return {
        "city": summary,
        "city_day_mae": checks.groupby("method")
        .absolute_error.mean()
        .sort_values()
        .to_dict(),
        "weekday_profile": predictions.groupby(["city", "weekday"], sort=False)
        .all_paid.mean()
        .unstack("city")
        .to_dict(),
    }
