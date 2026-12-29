{% macro latest_raw(endpoint, id_field) %}
    select payload
    from {{ source('raw', 'api_records') }}
    where endpoint = '{{ endpoint }}'
      and run_id <= '{{ var("as_of_run", "~") }}'
    qualify row_number() over (
        partition by payload->>'$.{{ id_field }}'
        order by run_id desc
    ) = 1
{% endmacro %}
