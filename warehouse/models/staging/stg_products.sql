with source as ({{ latest_raw('products', 'product_id') }})

select
    cast(payload->>'$.product_id' as integer) as product_id,
    payload->>'$.name' as product_name,
    payload->>'$.category' as category,
    cast(payload->>'$.unit_price' as decimal(12, 2)) as unit_price
from source
