"""Four-week city scenarios. Scale assigned-user averages, including zeros."""

import math


def simulate(row, stores, retention=1.0, avoidable=1.0):
    if stores not in (2, 3, 4) or not (0 <= retention <= 1 and 0 <= avoidable <= 1):
        raise ValueError("Select 2–4 stores and proportions in [0,1]")
    cost, gross = float(row["site_bill"]), float(row["variable"])
    if stores == 4:
        retention = 1.0
    bill = 4 * cost - (4 - stores) * cost * avoidable
    return {
        "bill": bill,
        "cm": retention * gross - bill,
        "delta": (retention - 1) * gross + 4 * cost - bill,
        "threshold": bill / gross if gross > 0 else math.inf,
    }


def project(db):
    import pandas as pd

    frame = db.sql("""
        with per_user as (
          select u.city,u.experiment_group as arm,u.customer_id,
                 count(f.order_id) as orders,coalesce(sum(f.variable_cm),0) as v
          from users u left join launched f on u.customer_id=f.customer_id
               and f.band='Night' and f.wk between 5 and 8
          group by all
        )
        select city,arm,count(*) as assigned,
          sum(count(*)) over(partition by city)::int as eligible,
          avg(orders) as freq,avg(v) as value, stddev_samp(v)/sqrt(count(*)) as se
        from per_user group by city,arm order by city,arm""").df()
    bill = (
        db.sql("select night_store_cost_per_store_per_night_inr from costs").fetchall()[
            0
        ][0]
        * 28
    )
    assert len(frame) == 8 and frame.assigned.sum() == 42000 and bill == 64400
    assert (
        db.sql(
            "select count(*) from (select city from stores where night_enabled group by city having count(*)=4)"
        ).fetchall()[0][0]
        == 4
    )
    rows = []
    for x in frame.itertuples():
        r = {
            "city": x.city,
            "arm": x.arm,
            "assigned": x.assigned,
            "eligible": x.eligible,
            "orders": x.freq * x.eligible,
            "variable": x.value * x.eligible,
            "site_bill": bill,
        }
        for k in (4, 3, 2):
            test = simulate(r, k)
            r[f"cm{k}"] = test["cm"]
            r[f"threshold{k}"] = test["threshold"]
        radius = 1.96 * x.se * x.eligible
        r.update(lo=r["cm4"] - radius, hi=r["cm4"] + radius)
        rows.append(r)
    pd.DataFrame(rows).to_csv("output/scenarios.csv", index=False, float_format="%.12g")
