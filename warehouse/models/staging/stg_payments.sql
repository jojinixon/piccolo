with source as ({{ latest_raw('payments', 'payment_id') }})

select
    cast(payload->>'$.payment_id' as integer) as payment_id,
    cast(payload->>'$.order_id' as integer) as order_id,
    cast(payload->>'$.amount' as decimal(12, 2)) as amount,
    payload->>'$.method' as method,
    cast(payload->>'$.paid_at' as timestamp) as paid_at
from source
