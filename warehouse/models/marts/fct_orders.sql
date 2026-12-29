select
    order_id,
    customer_id,
    cast(ordered_at as date) as order_date,
    status,
    cast(item_count as integer) as item_count,
    cast(gross_amount as decimal(14, 2)) as gross_amount,
    cast(paid_amount as decimal(14, 2)) as paid_amount,
    cast(revenue as decimal(14, 2)) as revenue
from {{ ref('int_order_totals') }}
