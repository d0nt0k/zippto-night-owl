"""Customer-randomized ITT, with ratio influence functions aggregated by user."""

import json
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats


def analyze(db):
    u = (
        db.sql(
            "select *,datediff('day',signup_date,assigned_at) tenure from users order by customer_id"
        )
        .df()
        .set_index("customer_id")
    )
    d = db.sql(
        "select customer_id,d,city,post,band,wk,arm,gmv,delivery_fee,variable_cm,cm from fact order by order_id"
    ).df()
    night = d[d.band == "Night"]
    assert (night.delivery_fee.eq(0) == night.arm.eq("free_delivery")).all() and set(
        night.delivery_fee
    ) == {0, 25}
    assert d.loc[d.band == "Day", "delivery_fee"].eq(15).all()
    T = (u.experiment_group == "free_delivery").values

    def totals(rows, col=None):
        g = rows.groupby("customer_id")
        return (
            (g[col].sum() if col else g.size())
            .reindex(u.index, fill_value=0)
            .to_numpy(float)
        )

    base = d[~d.post]
    pre = totals(base)
    n = totals(night)
    buyer = (n > 0).astype(float)
    day = d[d.post & (d.band == "Day")]
    post = totals(day)
    amounts = totals(night, "gmv")
    vc = totals(night, "variable_cm")
    cm = totals(night, "cm")
    assert n.sum() == 29343 and len(T) == 42000
    meta = {
        "free": int(T.sum()),
        "control": int((~T).sum()),
        "buyers": int(buyer.sum()),
        "repeat": int((n >= 2).sum()),
        "srm": stats.binomtest(T.sum(), len(T)).pvalue,
        "city_p": stats.chi2_contingency(pd.crosstab(T, u.city))[1],
    }
    out = []

    def compare(name, y, x=None):
        # Estimate ratios of totals; residual variance includes within-user covariance.
        if x is None:
            x = np.ones_like(y)

        def arm(mask):
            r = y[mask].mean() / x[mask].mean()
            influence = (y[mask] - r * x[mask]) / x[mask].mean()
            return r, influence.var(ddof=1) / mask.sum()

        c, v0 = arm(~T)
        f, v1 = arm(T)
        se = np.sqrt(v0 + v1)
        delta = f - c
        out.append(
            {
                "metric": name,
                "control": c,
                "free": f,
                "delta": delta,
                "lo": delta - 1.96 * se,
                "hi": delta + 1.96 * se,
                "p": 2 * stats.norm.sf(abs(delta / se)),
            }
        )
        if name == "Orders / user":
            error = 1.96 * np.sqrt(v0 / c**2 + v1 / f**2)
            meta.update(
                lift_lo=100 * (f / c * np.exp(-error) - 1),
                lift_hi=100 * (f / c * np.exp(error) - 1),
            )

    balance = []
    for k, y in {
        "Tenure (days)": u.tenure.values,
        "Pre orders": pre,
        "Pre GMV": totals(base, "gmv"),
        **{
            city: u.city.eq(city).values.astype(float)
            for city in sorted(u.city.unique())
        },
    }.items():
        compare(k, y)
        row = out.pop()
        row["smd"] = row["delta"] / np.sqrt((y[T].var(ddof=1) + y[~T].var(ddof=1)) / 2)
        balance.append(row)
    compare("Conversion (pp)", buyer * 100)
    compare("Orders / user", n)
    compare("Orders / buyer", n, buyer)
    compare("AOV", amounts, n)
    compare("CM / order", cm, n)
    compare("CM / user", cm)
    compare("Variable CM / user", vc)
    compare("Repeat buyers / assigned (pp)", (n >= 2) * 100.0)
    compare("Day orders / user", post)
    compare("Day variable CM / user", totals(day, "variable_cm"))
    compare("All variable CM / user", vc + totals(day, "variable_cm"))
    weeks = []
    for i in range(1, 9):
        y = totals(night[night.wk == i])
        weeks.append(y)
        compare("W" + str(i), y)
    assert np.array_equal(sum(weeks), n)
    compare("Late minus early", np.mean(weeks[4:], axis=0) - np.mean(weeks[:4], axis=0))
    compare("Weekly slope", np.dot(np.arange(8) - 3.5, weeks) / 42)
    # Keep the randomized denominator even for behavior that requires two purchases.
    start = len(out)
    early, late = sum(weeks[:4]), sum(weeks[4:])
    both = (early > 0) & (late > 0)
    meta["both_halves"] = int(both.sum())
    compare(
        "Two or more nights",
        100.0 * (totals(night.drop_duplicates(["customer_id", "d"])) >= 2),
    )
    compare("Two or more weeks", 100.0 * (np.count_nonzero(weeks, axis=0) >= 2))
    compare("Both halves", 100.0 * both)
    compare("Active W5-8", 100.0 * (late > 0))
    compare("W1-4 orders/user", early)
    compare("W5-8 orders/user", late)
    compare("W8 orders/user", weeks[-1])
    compare("W8 variable CM/user", totals(night[night.wk == 8], "variable_cm"))
    habit = out[start:]
    del out[start:]
    for i, row in enumerate(habit):
        row["unit"] = "pp" if i < 4 else "INR" if i == 7 else "orders"
    # Daytime selection, descriptive. ANCOVA with robust HC1 uncertainty.
    X = np.column_stack(
        [
            np.ones(len(T)),
            buyer,
            pre,
            T,
            u.tenure,
            pd.get_dummies(u.city, drop_first=True),
        ]
    ).astype(float)
    for outcome, y in [("orders", n), ("profit", vc)]:
        # Robustness to the small tenure imbalance. Exclude post-treatment variables.
        Z = np.delete(X, 1, axis=1)
        beta = np.linalg.lstsq(Z, y, rcond=None)[0]
        e = y - Z @ beta
        inv = np.linalg.inv(Z.T @ Z)
        cov = (
            inv
            @ ((Z * e[:, None]).T @ (Z * e[:, None]))
            @ inv
            * len(T)
            / (len(T) - Z.shape[1])
        )
        radius = 1.96 * np.sqrt(cov[2, 2])
        meta["adjusted_" + outcome] = [beta[2], beta[2] - radius, beta[2] + radius]
    # Independent direct Welch check on user counts.
    assert (
        abs(stats.ttest_ind(n[T], n[~T], equal_var=False).pvalue - out[1]["p"]) < 1e-11
    )
    assert abs((cm.sum() + 2060800) - vc.sum()) < 1e-6
    b = np.linalg.lstsq(X, post, rcond=None)[0]
    residual = post - X @ b
    inv = np.linalg.inv(X.T @ X)
    cov = (
        inv
        @ ((X * residual[:, None]).T @ (X * residual[:, None]))
        @ inv
        * len(T)
        / (len(T) - X.shape[1])
    )
    half = 1.96 * np.sqrt(cov[1, 1])
    # Descriptive difference in user means with a Welch interval, including zero orders.
    left, right = post[n > 0], post[n == 0]
    day_gap = stats.ttest_ind(left, right, equal_var=False).confidence_interval()
    meta.update(
        raw_day_diff=left.mean() - right.mean(),
        raw_day_lo=day_gap.low,
        raw_day_hi=day_gap.high,
        day_buyer=post[n > 0].mean(),
        day_other=post[n == 0].mean(),
        pre_buyer=pre[n > 0].mean(),
        pre_other=pre[n == 0].mean(),
        adjusted=b[1],
        adj_lo=b[1] - half,
        adj_hi=b[1] + half,
    )
    # City policy simulation: hold operations fixed, scale each arm's observed variable CM per user.
    policy = []
    for city in sorted(u.city.unique()) + ["All"]:
        m = (u.city == city).values if city != "All" else np.ones(len(T), dtype=bool)
        fixed = 2300 * 56 * (16 if city == "All" else 4)
        line = {"city": city, "users": m.sum()}
        for label, mask in [("paid", m & ~T), ("free", m & T)]:
            avg = vc[mask].mean()
            err = 1.96 * vc[mask].std(ddof=1) / np.sqrt(mask.sum())
            line.update(
                {
                    label: avg * m.sum() - fixed,
                    label + "_lo": (avg - err) * m.sum() - fixed,
                    label + "_hi": (avg + err) * m.sum() - fixed,
                }
            )
        policy.append(line)
    for name, rows in [
        ("balance", balance),
        ("experiment", out),
        ("policy", policy),
        ("habit", habit),
    ]:
        f = pd.DataFrame(rows)
        print(f.round(6).to_string(index=False))
        f.to_csv("output/" + name + ".csv", index=False, float_format="%.10g")
    print(meta)
    Path("output/cohorts.json").write_text(json.dumps(meta, indent=2, default=float))
