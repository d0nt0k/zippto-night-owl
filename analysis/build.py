"""Rebuild from the supplied archive, never from dashboard outputs."""

import hashlib
import json
import sys
import zipfile
from pathlib import Path

import duckdb


def load(path):
    assert (
        hashlib.sha256(path.read_bytes()).hexdigest()
        == "51695f151f550dbf3268389acac242c2fae7973002977125c353b34df342946e"
    )
    with zipfile.ZipFile(path) as z:
        assert z.testzip() is None and len(z.namelist()) == 9
        z.extractall("raw")
    db = duckdb.connect()
    db.execute("set threads=1")
    db.execute(Path("sql/01_clean.sql").read_text())
    return db


def audit(db):
    def n(sql):
        return db.execute("select count(*) from " + sql).fetchall()[0][0]

    def unique(table, key):
        return n(f"(select {key} from {table} group by 1 having count(*)>1)")

    for t, k in [
        ("events", "order_id"),
        ("stores", "store_id"),
        ("users", "customer_id"),
        ("riders", "rider_id"),
        ("rates", "hour"),
        ("refunds", "parent_id"),
    ]:
        assert not unique(t, k), t
    assert (
        n("users")
        == n("read_csv('raw/customers.csv')")
        == n("read_csv('raw/experiment_assignment.csv')")
        == 42000
    )
    assert (
        n(
            "users where assigned_at='2026-09-28' and experiment_group in ('free_delivery','control')"
        )
        == 42000
    )
    assert not n(
        "raw where ends_with(created_at,'Z') is distinct from (source_system='legacy_pos')"
    )
    assert not n(
        "events where city is null or ist is null or is_test is distinct from (customer_id='C_TEST_QA')"
    )
    assert not n("""delivered d left join riders r using(rider_id) left join users u using(customer_id)
        join stores s on d.store_id=s.store_id
        where d.city is distinct from r.city or d.city is distinct from u.city or arm is null
        or (band='Night' and (not post or not night_enabled)) or d.d<u.signup_date
        or on_time is null or gmv<=0 or discount not between 0 and gmv or refund not between 0 and gmv""")
    assert n("delivered") == n("valid where status='DELIVERED'")
    assert not n("""refunds r left join delivered d on r.parent_id=d.order_id
        where d.order_id is null or r.customer_id<>d.customer_id or r.store_id<>d.store_id
        or r.refund<=0 or posted<>ist+interval 6 hour""")
    assert n("valid") == n("delivered") + n("refunds") + n(
        "valid where status='CANCELLED'"
    )
    a = {t: n(t) for t in ["raw", "events", "valid", "refunds", "delivered"]}
    checks = {
        "exact": "(select distinct * from raw)",
        "utc": "raw where ends_with(created_at,'Z')",
        "aliases": "raw r join stores s using(store_id) where r.city<>s.city",
        "labels": "(select distinct city from raw)",
        "tests": "raw where is_test",
        "cancel": "valid where status='CANCELLED'",
        "post": "delivered where post",
        "night": "delivered where band='Night'",
        "wrong_band": "raw where ends_with(created_at,'Z') and (substr(created_at,12,2)::int<4)<>( (substr(created_at,12,2)::int*60+substr(created_at,15,2)::int+330)%1440 <240)",
        "refund_cross": "refunds r join delivered o on parent_id=order_id where (hour(posted)<4)<>(hr<4)",
        "late": "refunds where posted>=timestamp '2026-11-23'",
    }
    checks["wrong_launch"] = (
        "raw where ends_with(created_at,'Z') and created_at>='2026-09-27T18:30:00Z' and created_at<'2026-09-28'"
    )
    a.update({k: n(q) for k, q in checks.items()})
    print(a)
    Path("output/audit.json").write_text(json.dumps(a, indent=2))
    db.sql("""select r.city as original,s.city as canonical,count(*) as raw_rows from raw r
      join stores s using(store_id) group by all order by 2,1""").df().to_csv(
        "output/cities.csv", index=False
    )
    db.sql("""with counts as (select status,is_test,order_id,count(*) as copies from raw group by all)
      select status,is_test,sum(copies)::int raw_rows,count(*) as unique_events,
      sum(copies-1)::int as removed from counts group by all order by 1,2""").df().to_csv(
        "output/duplicates.csv", index=False
    )


if __name__ == "__main__":
    db = load(Path(sys.argv[1]))
    audit(db)
    from metrics import compute

    compute(db)
    from experiment import analyze

    analyze(db)
    from scenarios import payback, project

    project(db)
    payback()
    from pilot import plan

    plan(db)
    from forecast import forecast

    forecast(db)
    from dashboard_data import export

    export(db)
