select
    order_date,
    cast(count(*) as integer) as order_count,
    cast(sum(revenue) as decimal(14, 2)) as revenue
from {{ ref('fct_orders') }}
group by order_date
