with source as ({{ latest_raw('order_items', 'order_item_id') }})

select
    cast(payload->>'$.order_item_id' as integer) as order_item_id,
    cast(payload->>'$.order_id' as integer) as order_id,
    cast(payload->>'$.product_id' as integer) as product_id,
    cast(payload->>'$.quantity' as integer) as quantity,
    cast(payload->>'$.unit_price' as decimal(12, 2)) as unit_price
from source
