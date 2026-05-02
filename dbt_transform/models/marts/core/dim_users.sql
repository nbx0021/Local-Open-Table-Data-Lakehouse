with users as (
    select * from {{ ref('stg_users') }}
),
orders as (
    select * from {{ ref('stg_orders') }}
),
user_orders_summary as (
    select
        user_id,
        count(order_id) as total_orders,
        sum(total_amount) as lifetime_value,
        min(order_timestamp) as first_order_date,
        max(order_timestamp) as last_order_date
    from orders
    where status = 'completed'
    group by user_id
)

select
    u.user_id,
    u.name,
    u.email,
    u.signup_date,
    coalesce(o.total_orders, 0) as total_orders,
    coalesce(o.lifetime_value, 0) as lifetime_value,
    o.first_order_date,
    o.last_order_date,
    date_diff('day', u.signup_date, current_date) as days_since_signup
from users u
left join user_orders_summary o on u.user_id = o.user_id
