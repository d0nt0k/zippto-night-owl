"""Remove synthetic demand in memory only. Every liability must survive."""

from pathlib import Path

import duckdb

con = duckdb.connect()
con.execute(Path("sql/01_clean.sql").read_text())
for where, idle, unassigned in [
    ("store_id='SBEN00' and d='2026-09-28'", 2300, 0),
    ("city='Bengaluru' and d='2026-09-28'", 9200, 9200),
    ("city='Bengaluru'", 515200, 515200),
    ("true", 2060800, 2060800),
]:
    con.execute("begin")
    con.execute(f"delete from delivered where band='Night' and {where}")
    con.execute(Path("sql/02_margin.sql").read_text())
    assert con.sql("select sum(bill) from calendar where n=0").fetchall() == [(idle,)]
    assert con.sql("select coalesce(sum(liability),0) from unallocated").fetchall() == [
        (unassigned,)
    ]
    total, variable = con.sql(
        "select sum(fixed_cost),coalesce(sum(variable_cm) filter(band='Night'),0) from launched"
    ).fetchall()[0]
    assert abs(total + unassigned - 2060800) < 1e-4
    frame = (
        con.sql(Path("sql/economics.sql").read_text())
        .df()
        .query("band=='Night'")
        .set_index("market")
    )
    assert abs(frame.loc["All", "contribution"] - (variable - 2060800)) < 1e-4
    assert frame.loc["All", "vacant"] == idle
    assert (frame.cm_per_order.isna() == (frame.orders == 0)).all()
    if unassigned >= 515200:
        assert frame.loc["Bengaluru", "contribution"] == -515200
    if unassigned == 9200:
        assert con.sql(
            "select orders,contribution from city_ledger where city='Bengaluru' and d='2026-09-28' and band='Night'"
        ).fetchall() == [(0, -9200)]
    con.execute("rollback")
print("Empty store, city-night, city and network retained all 896 bills.")
