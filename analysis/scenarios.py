"""Four-week city scenarios. Scale assigned-user averages, including zeros."""

import math


def simulate(row, stores, retention=1.0, avoidable=1.0):
    if stores not in (2, 3, 4) or not (0 <= retention <= 1 and 0 <= avoidable <= 1):
        raise ValueError("Select 2–4 stores and proportions in [0,1]")
    cost, gross = float(row["site_bill"]), float(row["variable"])
    if stores == 4:
        retention = 1.0
    bill = 4 * cost - (4 - stores) * cost * avoidable
    # A fixed retention share scales both the mean and its sampling error.
    # Undo the original four-store bill before applying the new cost structure.
    lo, hi = [retention * (float(row[k]) + 4 * cost) - bill for k in ("lo", "hi")]
    needed = (
        max(0, (4 * cost - retention * gross) / ((4 - stores) * cost))
        if stores < 4
        else None
    )
    return {
        "lo": lo,
        "hi": hi,
        "savings_needed": needed,
        "status": "Gain across the interval"
        if lo > 0
        else "Loss across the interval"
        if hi < 0
        else "Break-even uncertain",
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
        baseline = r["variable"] - 4 * bill
        radius = 1.96 * x.se * x.eligible
        r.update(lo=baseline - radius, hi=baseline + radius)
        for k in (4, 3, 2):
            test = simulate(r, k)
            r[f"cm{k}"] = test["cm"]
            r[f"threshold{k}"] = test["threshold"]
        case = simulate(r, 2, 0.9, 1)
        r.update(
            pilot_cm=case["cm"],
            pilot_lo=case["lo"],
            pilot_hi=case["hi"],
            pilot_savings=case["savings_needed"],
        )
        rows.append(r)
    pd.DataFrame(rows).to_csv("output/scenarios.csv", index=False, float_format="%.12g")


def payback():
    """Break-even demand after withdrawal, at fixed illustrative future economics."""
    import pandas as pd

    scenarios = pd.read_csv("output/scenarios.csv")
    paid = scenarios[scenarios.arm == "control"]
    base = paid.variable.sum() / paid.orders.sum()
    outcomes = pd.read_csv("output/experiment.csv").set_index("metric")
    all_users = int(scenarios.assigned.sum())
    treated = int(all_users - paid.assigned.sum())
    rows = []
    for label, metric in [
        ("Night", "Variable CM / user"),
        ("All hours", "All variable CM / user"),
    ]:
        lost = -outcomes.loc[metric, "delta"]
        for factor in [0.8, 1, 1.2]:
            unit = base * factor
            extra = lost / unit
            rows.append(
                {
                    "scope": label,
                    "factor": factor,
                    "unit_cm": unit,
                    "loss_per_user": lost,
                    "extra_per_user": extra,
                    "treated": treated,
                    "all_users": all_users,
                    "treated_target": math.ceil(treated * extra),
                    "rollout_target": math.ceil(all_users * extra),
                }
            )
    pd.DataFrame(rows).to_csv("output/payback.csv", index=False, float_format="%.12g")
