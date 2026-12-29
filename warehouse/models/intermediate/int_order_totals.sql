-- One row per order. Items and payments are each summed before joining.
with items as (
    select
        order_id,
        sum(quantity) as item_count,
        sum(quantity * unit_price) as gross_amount
    from {{ ref('stg_order_items') }}
    group by order_id
),

payments as (
    select order_id, sum(amount) as paid_amount
    from {{ ref('stg_payments') }}
    group by order_id
)

select
    orders.order_id,
    orders.customer_id,
    orders.status,
    orders.ordered_at,
    coalesce(items.item_count, 0) as item_count,
    coalesce(items.gross_amount, 0) as gross_amount,
    coalesce(payments.paid_amount, 0) as paid_amount,
    case
        when orders.status = 'cancelled' then 0
        else coalesce(payments.paid_amount, 0)
    end as revenue
from {{ ref('stg_orders') }} as orders
left join items on orders.order_id = items.order_id
left join payments on orders.order_id = payments.order_id
