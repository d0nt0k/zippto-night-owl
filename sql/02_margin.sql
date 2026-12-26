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
create table fact as
with cityday as (
 select city,d,sum(if(n=0,bill,0)) as idle, sum(n) as volume from calendar group by all
)
select x.*, gross_margin_on_goods*(gmv-discount)+delivery_fee as revenue,
 rider_cost_per_order as rider, packaging_cost_per_order as pack,
 revenue-rider-pack as variable_cm, coalesce(k.bill/nullif(k.n,0),0) as active_cost,
 if(band='Night',i.idle/nullif(i.volume,0),0) as idle_cost,
 active_cost+idle_cost as fixed_cost, variable_cm-fixed_cost as cm
from delivered x join rates h on x.hr=h.hour cross join costs
left join calendar k on x.store_id=k.store_id and x.d=k.d and x.band='Night'
left join cityday i on x.city=i.city and x.d=i.d;
create view launched as from fact where post;
