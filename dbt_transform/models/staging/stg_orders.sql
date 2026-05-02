select
    order_id,
    user_id,
    cast(total_amount as double) as total_amount,
    try_cast(order_timestamp as timestamp) as order_timestamp,
    status,
    try_cast(ingested_at as timestamp) as ingested_at
from delta_scan('../lakehouse-delta/silver/orders')
