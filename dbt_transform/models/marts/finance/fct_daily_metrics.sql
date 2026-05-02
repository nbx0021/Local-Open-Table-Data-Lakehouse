with orders as (
    select * from {{ ref('stg_orders') }}
),
events as (
    select * from {{ ref('stg_clickstream') }}
),
daily_orders as (
    select
        date_trunc('day', order_timestamp) as metric_date,
        count(order_id) as total_orders,
        sum(total_amount) as total_revenue,
        count(distinct user_id) as unique_purchasing_users
    from orders
    where status = 'completed'
    group by 1
),
daily_events as (
    select
        date_trunc('day', event_timestamp) as metric_date,
        count(event_id) as total_events,
        count(distinct user_id) as unique_active_users
    from events
    group by 1
)

select
    coalesce(o.metric_date, e.metric_date) as metric_date,
    coalesce(o.total_orders, 0) as total_orders,
    coalesce(o.total_revenue, 0) as total_revenue,
    coalesce(o.unique_purchasing_users, 0) as unique_purchasing_users,
    coalesce(e.total_events, 0) as total_events,
    coalesce(e.unique_active_users, 0) as unique_active_users
from daily_orders o
full outer join daily_events e on o.metric_date = e.metric_date
