with source as ({{ latest_raw('orders', 'order_id') }})

select
    cast(payload->>'$.order_id' as integer) as order_id,
    cast(payload->>'$.customer_id' as integer) as customer_id,
    payload->>'$.status' as status,
    cast(payload->>'$.ordered_at' as timestamp) as ordered_at
from source
