-- Q1 | Delivered orders, all 16 weeks
select count(*) as orders from delivered;
-- Q2 | Net GMV by city (INR)
select city, sum(net_gmv) as net_gmv_inr
from launched group by city order by 2 desc;
-- Q3 | Night share (%)
select 100*avg((band='Night')::int) as night_pct
from launched;
-- Q4 | Gross AOV (INR)
select band, avg(gmv) as aov
from launched group by band order by band desc;
-- Q5 | Delivered on time (%)
select band, 100*avg(on_time) as on_time_pct
from launched group by band order by band desc;
-- Q6 | Contribution per order (INR)
select band, sum(contribution)/nullif(sum(orders),0) as cm_per_order
from city_ledger group by band order by band desc;
-- Q7 | Lowest night contribution per order (INR)
select city, sum(contribution)/sum(orders) as cm_per_order
from city_ledger where band='Night' group by city
having sum(orders)>0 order by 2 limit 1;
-- Q8 | Repeat among night buyers (%)
select 100*avg((n>=2)::int) as repeat_pct from (
 select customer_id, count(*) n from launched
 where band='Night' group by customer_id);
-- Q9 | Refunded GMV / gross GMV (%)
select band, 100*sum(refund)/sum(gmv) as refund_pct
from launched group by band order by band desc;
-- Q10 | Duplicate event rows removed
select count(*)-count(distinct order_id) as removed
from raw;
-- Q11 | Raw UTC timestamps
select count(*) as utc_rows from raw
where ends_with(created_at,'Z');
-- Q12 | Night orders per assigned user and relative lift
with rates as (
 select experiment_group, count(l.order_id)*1.0/
 count(distinct u.customer_id) as freq from users u
 left join launched l on l.customer_id=u.customer_id
 and l.band='Night' group by experiment_group)
select max(freq) filter(experiment_group='free_delivery') as free,
 max(freq) filter(experiment_group='control') as control,
 100*(free/control-1) as lift_pct from rates;
