
{{ config(materialized='table') }}

with tokens as (
    select *
    from {{ ref('dim_tokens') }}
),

transfer_summary as (
    select
        contract_address,

        count(distinct unique_id) as num_transfers,
        count(distinct from_address) as unique_senders,
        count(distinct to_address) as unique_receivers,

        count(distinct from_address)
            + count(distinct to_address) as sender_receiver_count,

        sum(value) as total_transfer_value,

        min(block_timestamp) as first_transfer_at,
        max(block_timestamp) as last_transfer_at

    from {{ ref('fct_transfers') }}
    group by contract_address
)

select
    t.contract_address,
    t.chain_id,
    t.token_name,
    t.token_symbol,
    t.token_decimals,

    t.authenticity_status,
    t.has_symbol_impersonation,
    t.has_name_impersonation,

    t.is_source_verified,
    t.contract_creator,

    coalesce(s.num_transfers, 0) as num_transfers,
    coalesce(s.unique_senders, 0) as unique_senders,
    coalesce(s.unique_receivers, 0) as unique_receivers,
    coalesce(s.sender_receiver_count, 0) as sender_receiver_count,

    s.total_transfer_value,
    s.first_transfer_at,
    s.last_transfer_at

from tokens t

left join transfer_summary s
    on t.contract_address = s.contract_address
