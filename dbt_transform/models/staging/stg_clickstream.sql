select
    event_id,
    user_id,
    event_type,
    device,
    try_cast(timestamp as timestamp) as event_timestamp,
    try_cast(ingested_at as timestamp) as ingested_at
from delta_scan('../lakehouse-delta/silver/clickstream')
