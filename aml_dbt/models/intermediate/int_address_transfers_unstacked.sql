{{ config(materialized='view') }}

with transfers as (
    select
        *
    from {{ ref('stg_transfers') }}
),

outgoing as (
    select 
        unique_id,
        block_num,
        block_timestamp,
        tx_hash,
        from_address as address,
        to_address as counterparty_address,
        value,
        asset,
        category,
        contract_address,
        token_decimals,
        raw_value,
        loaded_at,
        'OUTGOING' as direction
    from transfers
),

incoming as (
    select 
        unique_id,
        block_num,
        block_timestamp,
        tx_hash,
        to_address as address,
        from_address as counterparty_address,
        value,
        asset,
        category,
        contract_address,
        token_decimals,
        raw_value,
        loaded_at,
        'INCOMING' as direction
    from transfers
)

select * from outgoing

union all

select * from incoming