-- Run from repo root via analysis/build.py. Keep timestamps literal until the source is known.
create table raw as select * from read_csv('raw/orders.csv', types={
 'created_at':'VARCHAR','gmv':'DECIMAL(12,2)','discount':'DECIMAL(12,2)','delivery_fee':'DECIMAL(12,2)'});
create table stores as from read_csv('raw/stores.csv');
create table riders as from read_csv('raw/riders.csv');
create table users as from read_csv('raw/customers.csv') c join read_csv('raw/experiment_assignment.csv') a using(customer_id);
create table rates as from read_csv('raw/cost_rider_by_hour.csv');
create table costs as from read_json_auto('raw/cost_sheet.json');

create table normalized as
select r.* exclude(city,created_at,source_system), s.city,
       replace(left(created_at,19),'T',' ')::timestamp
       + if(ends_with(created_at,'Z'), interval 330 minute, interval 0 minute) as ist
from raw r left join stores s using(store_id);
-- The build fails if distinct normalized rows still have the same event ID.
create table events as select distinct * from normalized;
create table valid as from events where not is_test;
create table refunds as
select regexp_replace(order_id,'-R$','') as parent_id, -gmv as refund, ist as posted,
       customer_id, store_id
from valid where status='REFUNDED';
create table delivered as
select v.*, coalesce(r.refund,0) as refund, v.gmv-coalesce(r.refund,0) as net_gmv,
       v.ist::date as d, hour(v.ist) as hr, if(hour(v.ist)<4,'Night','Day') as band,
       v.ist>=timestamp '2026-09-28' as post,
       1+floor(date_diff('day',date '2026-09-28',v.ist::date)/7)::int as wk,
       (delivered_minutes<=promised_minutes)::int as on_time, u.experiment_group as arm
from valid v left join refunds r on v.order_id=r.parent_id
left join users u on v.customer_id=u.customer_id
where status='DELIVERED';
