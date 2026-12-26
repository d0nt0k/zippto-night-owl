import json
import re
from pathlib import Path


def compute(db):
    db.execute(Path("sql/02_margin.sql").read_text())
    assert db.sql("select count(*),count(distinct order_id) from fact").fetchall() == [
        (316981, 316981)
    ]
    assert db.sql("select count(*),sum(bill) from calendar").fetchall() == [
        (896, 2060800)
    ]
    assert db.sql("""select count(*) from (select city,d,sum(bill) b from calendar group by all)
     full join (select city,d,sum(amount) c from (
        select city,d,fixed_cost as amount from launched where band='Night'
        union all select city,d,liability from unallocated
     ) group by all)
     using(city,d) where c is null or b is null or abs(b-c)>0.0001""").fetchall() == [
        (0,)
    ]
    for name, sql in [
        ("service", Path("sql/service.sql").read_text()),
        ("economics", Path("sql/economics.sql").read_text()),
        (
            "store_nights",
            "select city,store_id,count(*) nights,countif(n=0) empty_nights,sum(n) orders,sum(bill) cost from calendar group by all order by 1,2",
        ),
    ]:
        f = db.sql(sql).df()
        print(f.round(3).to_string(index=False))
        f.to_csv("output/" + name + ".csv", index=False, float_format="%.6f")
    results = []
    lines = [
        "# Answer table",
        "",
        "Run after sql/01_clean.sql and sql/02_margin.sql in DuckDB. INR, IST. All figures since launch except Q1, Q10 and Q11.",
        "",
        "| ID | Question | Result | SQL |",
        "|---|---|---|---|",
    ]
    for i, block in enumerate(
        re.split(
            r"^-- Q\d+ \| ", Path("sql/answers.sql").read_text(), flags=re.MULTILINE
        )[1:],
        1,
    ):
        title, sql = block.strip().split("\n", 1)
        f = db.sql(sql).df()
        records = json.loads(f.to_json(orient="records", double_precision=10))

        def fmt(v, i=i):
            if isinstance(v, str):
                return v
            if isinstance(v, int):
                return f"{v:,}"
            return f"{v:,.7f}" if i == 12 else f"{v:,.2f}"

        result = " · ".join(
            " ".join((k + " " if i == 12 else "") + fmt(v) for k, v in row.items())
            for row in records
        )
        results.append(
            {"id": i, "title": title, "answer": result, "sql": sql, "rows": records}
        )
        print(i, result)
        lines.append(
            f"| {i} | {title} | {result} | {chr(96)}{' '.join(sql.split())}{chr(96)} |"
        )
    assert len(results) == 12
    Path("output/answers.json").write_text(json.dumps(results, indent=2))
    Path("ANSWERS.md").write_text("\n".join(lines) + "\n")
