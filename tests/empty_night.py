"""Exercise a zero-order store-night without changing any source files."""

from pathlib import Path

import duckdb

con = duckdb.connect()
con.execute(Path("sql/01_clean.sql").read_text())
con.execute(
    """delete from delivered where store_id='SBEN00' and d='2026-09-28' and band='Night'"""
)
con.execute(Path("sql/02_margin.sql").read_text())
empty, bill = con.sql("select count(*),sum(bill) from calendar where n=0").fetchall()[0]
assert empty == 1 and bill == 2300
idle, total = con.sql("select sum(idle_cost),sum(fixed_cost) from launched").fetchall()[
    0
]
assert abs(idle - 2300) < 1e-5 and abs(total - 2060800) < 1e-5
print("The empty store-night still contributes its full ₹2,300 to cost.")
