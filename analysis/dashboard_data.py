"""Precompute each selectable population separately to keep repeat non-additive."""

import json
from itertools import combinations
from pathlib import Path


def export(db):
    body = {}
    dims = ["city", "band", "wk", "arm"]
    for extra in ["", "store_id", "hr"]:
        groups = [
            ",".join((*subset, *([extra] if extra else [])))
            for length in range(5)
            for subset in combinations(dims, length)
        ]
        cols = ",".join(dims) + ("," + extra if extra else "")
        # At most four grouping sets at a time to bound peak memory.
        for start in range(0, len(groups), 4):
            batch = groups[start : start + 4]
            # DuckDB needs every grouping dimension represented in at least one set.
            allcols = [
                c for c in cols.split(",") if any(c in g.split(",") for g in batch)
            ]
            select = ",".join(c if c in allcols else "null" for c in cols.split(","))
            sets = ",".join(
                "(" + g + ",customer_id)" if g else "(customer_id)" for g in batch
            )
            sql = f"""with buyers as (
               select {select},customer_id,count(*) as qty,sum(gmv) gross,sum(cm) profit,
               sum(on_time) timely,sum(discount) promo,sum(delivery_fee) fees,sum(rider) rides,
               sum(fixed_cost) stores,sum(refund) refunds,sum(pack) packs,sum(revenue) rev, count(*) filter(refund>0) returned, sum(if(refund>0,gmv,0)) refunded_baskets
               from launched group by grouping sets ({sets}))
               select {",".join(allcols)},sum(qty),sum(gross),sum(profit),sum(timely),
                count(*),countif(qty>1),sum(promo),sum(fees),sum(rides),sum(stores),
                sum(refunds),sum(packs),sum(rev),sum(returned),sum(refunded_baskets) from buyers group by all"""
            for row in db.sql(sql).fetchall():
                key = dict(zip(allcols, row))
                label = "|".join(
                    str(key.get(c) if key.get(c) is not None else "*")
                    for c in cols.split(",")
                )
                if extra:
                    label += "|" + extra
                values = [round(float(v), 6) for v in row[len(allcols) :]]
                assert label not in body
                body[label] = values
    assert body["*|Night|*|*"][:2] == [29343, 13940154.26]
    assert body["*|Night|*|*"][4:6] == [8968, 7687]
    assigned = {
        f"{city}|{arm}": n
        for city, arm, n in db.sql("""
      select coalesce(city,'*'),coalesce(experiment_group,'*'),count(*)
      from users group by cube(city,experiment_group)""").fetchall()
    }
    assert assigned["*|*"] == 42000
    bundle = {
        "cells": body,
        "answers": [
            {k: r[k] for k in ("id", "title", "answer")}
            for r in json.loads(Path("output/answers.json").read_text())
        ],
        "assigned": assigned,
        "audit": json.loads(Path("output/audit.json").read_text()),
    }
    for name in ["forecast", "cohorts"]:
        bundle[name] = json.loads(Path("output/" + name + ".json").read_text())
    import csv

    for name in ["experiment", "policy", "habit", "scenarios", "payback", "pilot"]:
        with open("output/" + name + ".csv") as file:
            bundle[name] = list(csv.DictReader(file))
    Path("data/cube.json").write_text(
        json.dumps(bundle, sort_keys=True, separators=(",", ":"))
    )
    print(len(body), "anonymous filter and drill-down cells")
