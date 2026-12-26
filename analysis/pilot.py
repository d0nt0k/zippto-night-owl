"""Paired city-night planning under assumed zero service deterioration."""

from math import sqrt

import numpy as np
import pandas as pd
from scipy.stats import nct, t


def service_power(pairs, sd, limit):
    # For harm H, reject H >= limit if the one-sided upper confidence bound
    # is below the limit. At true H=0 the noncentrality is +limit / SE.
    return nct.sf(t.ppf(0.95, pairs - 1), pairs - 1, limit * np.sqrt(pairs) / sd)


def plan(db):
    nights = db.sql("""
      select city,d,wk,100*avg(on_time) as ontime,100*sum(refund)/sum(gmv) as refunds
      from launched where band='Night' and city in ('Gurugram','Hyderabad')
      group by all order by city,d
    """).df()
    out = []
    for city, group in nights.groupby("city"):
        assert len(group) == 56 and group.d.nunique() == 56
        for measure, limit in [("ontime", 2.0), ("refunds", 0.5)]:
            # Each row is a consecutive pair of weeks, columns are weekdays.
            blocks = group[measure].to_numpy().reshape(4, 2, 7)
            diff = (blocks[:, 1, :] - blocks[:, 0, :]).ravel()
            sd = diff.std(ddof=1)
            choices = np.arange(7, 2001, 7)
            power = service_power(choices, sd, limit)
            n = int(choices[power >= 0.90][0])
            out.append(
                {
                    "city": city,
                    "measure": measure,
                    "limit": limit,
                    "pairs_observed": len(diff),
                    "sd": sd,
                    "margin14": t.ppf(0.95, 13) * sd / sqrt(14),
                    "power14": service_power(14, sd, limit),
                    "pairs90": n,
                    "weeks90": n * 2 // 7,
                    "power_at_target": service_power(n, sd, limit),
                }
            )
    pd.DataFrame(out).to_csv("output/pilot.csv", index=False, float_format="%.12g")
