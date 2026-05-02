select
    user_id,
    name,
    email,
    try_cast(signup_date as timestamp) as signup_date,
    try_cast(ingested_at as timestamp) as ingested_at
from delta_scan('../lakehouse-delta/silver/users')
