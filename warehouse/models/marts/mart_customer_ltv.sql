-- Every customer, including those who never ordered.
select
    customers.customer_id,
    customers.customer_name,
    cast(coalesce(orders.order_count, 0) as integer) as order_count,
    cast(coalesce(orders.lifetime_revenue, 0) as decimal(14, 2)) as lifetime_revenue,
    orders.first_order_at,
    orders.last_order_at
from {{ ref('dim_customers') }} as customers
left join {{ ref('int_customer_orders') }} as orders
    on customers.customer_id = orders.customer_id
