
{{ config(materialized='table') }}

with address_summary as (
    select
        address,
        count(distinct unique_id) as total_transfers,
        count(distinct counterparty_address) as unique_counterparties,
        min(block_timestamp) as first_seen_at,
        max(block_timestamp) as last_seen_at
    from {{ ref('int_address_transfers_unstacked') }}
    group by address
)

select *
from address_summary
