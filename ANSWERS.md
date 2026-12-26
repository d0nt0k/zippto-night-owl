# Answer table

Run after sql/01_clean.sql and sql/02_margin.sql in DuckDB. INR, IST. All figures since launch except Q1, Q10 and Q11.

| ID | Question | Result | SQL |
|---|---|---|---|
| 1 | Delivered orders, all 16 weeks | 316,981 | `select count(*) as orders from delivered;` |
| 2 | Net GMV by city (INR) | Bengaluru 32,123,771.74 · Mumbai 29,164,027.49 · Gurugram 17,017,372.66 · Hyderabad 16,815,852.52 | `select city, sum(net_gmv) as net_gmv_inr from launched group by city order by 2 desc;` |
| 3 | Night share (%) | 16.89 | `select 100*avg((band='Night')::int) as night_pct from launched;` |
| 4 | Gross AOV (INR) | Night 475.08 · Day 575.30 | `select band, avg(gmv) as aov from launched group by band order by band desc;` |
| 5 | Delivered on time (%) | Night 80.31 · Day 66.58 | `select band, 100*avg(on_time) as on_time_pct from launched group by band order by band desc;` |
| 6 | Contribution per order (INR) | Night -21.52 · Day 97.17 | `select band, sum(contribution)/nullif(sum(orders),0) as cm_per_order from city_ledger group by band order by band desc;` |
| 7 | Lowest night contribution per order (INR) | Hyderabad -52.14 | `select city, sum(contribution)/sum(orders) as cm_per_order from city_ledger where band='Night' group by city having sum(orders)>0 order by 2 limit 1;` |
| 8 | Repeat among night buyers (%) | 85.72 | `select 100*avg((n>=2)::int) as repeat_pct from ( select customer_id, count(*) n from launched where band='Night' group by customer_id);` |
| 9 | Refunded GMV / gross GMV (%) | Night 2.72 · Day 1.81 | `select band, 100*sum(refund)/sum(gmv) as refund_pct from launched group by band order by band desc;` |
| 10 | Duplicate event rows removed | 3,702 | `select count(*)-count(distinct order_id) as removed from raw;` |
| 11 | Raw UTC timestamps | 102,224 | `select count(*) as utc_rows from raw where ends_with(created_at,'Z');` |
| 12 | Night orders per assigned user and relative lift | free 0.7467058 control 0.6501292 lift_pct 14.8549978 | `with rates as ( select experiment_group, count(l.order_id)*1.0/ count(distinct u.customer_id) as freq from users u left join launched l on l.customer_id=u.customer_id and l.band='Night' group by experiment_group) select max(freq) filter(experiment_group='free_delivery') as free, max(freq) filter(experiment_group='control') as control, 100*(free/control-1) as lift_pct from rates;` |
