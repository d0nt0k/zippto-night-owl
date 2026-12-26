select coalesce(city,'All') as market,band,count(*) as orders,
 sum(gmv) as gross,sum(discount) as discounts,sum(refund) as refunds,
 sum(delivery_fee) as fees,sum(revenue) as revenue,sum(rider) as riders,
 sum(pack) as packaging,sum(active_cost) as occupied,sum(idle_cost) as vacant,
 sum(cm) as contribution, avg(cm) as cm_per_order,
 avg(cm-0.22*refund) as refund_adjusted_cm,avg(variable_cm) as before_store,
 avg(on_time)*100 as ontime_pct
from launched group by grouping sets ((city,band),(band)) order by 1,2 desc;
