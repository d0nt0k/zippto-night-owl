select coalesce(city,'All') as market,band,sum(orders)::bigint as orders,
 sum(gross) as gross,sum(discounts) as discounts,sum(refunds) as refunds,
 sum(fees) as fees,sum(revenue) as revenue,sum(riders) as riders,
 sum(packaging) as packaging,sum(occupied) as occupied,sum(vacant) as vacant,
 sum(contribution) as contribution,
 sum(contribution)/nullif(sum(orders),0) as cm_per_order,
 sum(contribution-0.22*refunds)/nullif(sum(orders),0) as refund_adjusted_cm,
 sum(variable)/nullif(sum(orders),0) as before_store,
 100*sum(timely)/nullif(sum(orders),0) as ontime_pct
from city_ledger group by grouping sets ((city,band),(band)) order by 1,2 desc;
