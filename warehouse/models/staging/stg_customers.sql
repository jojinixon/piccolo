with source as ({{ latest_raw('customers', 'customer_id') }})

select
    cast(payload->>'$.customer_id' as integer) as customer_id,
    payload->>'$.name' as customer_name,
    payload->>'$.email' as email,
    payload->>'$.city' as city,
    cast(payload->>'$.created_at' as timestamp) as created_at
from source
