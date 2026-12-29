select customer_id, customer_name, email, city, created_at
from {{ ref('stg_customers') }}
