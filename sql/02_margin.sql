-- Last service date is distinct from the last refund posting date.
create table calendar as
with slots as (
 select s.store_id,s.city,t.dt::date as d,c.night_store_cost_per_store_per_night_inr as bill
 from stores s cross join costs c cross join
 generate_series(date '2026-09-28',date '2026-11-22',interval 1 day) t(dt)
 where night_enabled
), demand as (
 select store_id,d,count(*) as n from delivered where band='Night' group by all
)
select slots.*,coalesce(n,0) as n from slots left join demand using(store_id,d);

-- Spread any empty slot's bill over the same city's other night orders that date.
create table cityday as
 select city,d,sum(if(n=0,bill,0)) as idle, sum(n) as volume from calendar group by all;

-- A completely empty city-night has no recipient. Keep it in the ledger.
create view unallocated as
select city,d,idle as liability from cityday where volume=0;

create table fact as
select x.*, gross_margin_on_goods*(gmv-discount)+delivery_fee as revenue,
 rider_cost_per_order as rider, packaging_cost_per_order as pack,
 revenue-rider-pack as variable_cm, coalesce(k.bill/nullif(k.n,0),0) as active_cost,
 if(band='Night',i.idle/nullif(i.volume,0),0) as idle_cost,
 active_cost+idle_cost as fixed_cost, variable_cm-fixed_cost as cm
from delivered x join rates h on x.hr=h.hour cross join costs
left join calendar k on x.store_id=k.store_id and x.d=k.d and x.band='Night'
left join cityday i on x.city=i.city and x.d=i.d;
create view launched as from fact where post;


-- One liability per city-date. Never require a delivery to count a bill.
create table city_ledger as
with costs_by_date as (
 select city,d,'Night' as band,sum(if(n>0,bill,0)) as occupied,
        sum(if(n=0,bill,0)) as vacant
 from calendar group by all
), sales as (
 select city,d,band,count(*) as orders, sum(gmv) as gross,sum(discount) as discounts,
        sum(refund) as refunds,sum(delivery_fee) as fees,sum(revenue) as revenue,
        sum(rider) as riders,sum(pack) as packaging,sum(on_time) as timely,
        sum(variable_cm) as variable
 from launched group by all
)
select city,d,band,coalesce(orders,0) as orders,coalesce(gross,0) as gross,
 coalesce(discounts,0) as discounts,coalesce(refunds,0) as refunds,
 coalesce(fees,0) as fees,coalesce(revenue,0) as revenue,
 coalesce(riders,0) as riders,coalesce(packaging,0) as packaging,
 coalesce(timely,0) as timely,coalesce(variable,0) as variable,
 coalesce(occupied,0) as occupied,coalesce(vacant,0) as vacant,
 coalesce(variable,0)-coalesce(occupied,0)-coalesce(vacant,0) as contribution
from sales full join costs_by_date using(city,d,band);
