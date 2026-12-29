-- One row per customer who has ordered.
select
    customer_id,
    count(*) as order_count,
    sum(revenue) as lifetime_revenue,
    min(ordered_at) as first_order_at,
    max(ordered_at) as last_order_at
from {{ ref('int_order_totals') }}
group by customer_id
