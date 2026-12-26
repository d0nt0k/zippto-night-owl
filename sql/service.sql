select band,promised_minutes,count(*) as orders,
  avg((delivered_minutes<=10)::int)*100 as within_ten_pct,
  avg(delivered_minutes) as mean_minutes
from launched group by all order by band;
