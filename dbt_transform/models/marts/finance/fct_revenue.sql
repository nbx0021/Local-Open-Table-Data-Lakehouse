with orders as (
    select * from {{ ref('stg_orders') }}
),
users as (
    select * from {{ ref('stg_users') }}
)

select 
    o.order_id,
    o.user_id,
    u.name as user_name,
    o.total_amount,
    o.order_timestamp,
    date_trunc('day', o.order_timestamp) as order_date
from orders o
join users u on o.user_id = u.user_id
where o.status = 'completed'