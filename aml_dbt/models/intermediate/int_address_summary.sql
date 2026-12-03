{{ config( materialized='view' ) }}

with transfers as (
    select
        *
    from {{ ref('int_address_transfers_unstacked') }}
),

address_summary as (
    select
        address,
        contract_address,
        asset,

        count(distinct unique_id) as num_transfers,

        count(distinct case when direction = 'OUTGOING' then unique_id end) as outgoing_transfers,  
        count(distinct case when direction = 'INCOMING' then unique_id end) as incoming_transfers,

        count(distinct counterparty_address) as unique_counterparties,
        sum(case when direction = 'OUTGOING' then value else 0 end) as total_outgoing_value,
        sum(case when direction = 'INCOMING' then value else 0 end) as total_incoming_value,
        min(block_timestamp) as first_seen_at,
        max(block_timestamp) as last_seen_at
    from transfers
    group by address, contract_address, asset
)

select * from address_summary