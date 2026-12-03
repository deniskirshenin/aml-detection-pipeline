{{ config(materialized='view') }}

with metadata as (
    select *
    from {{ ref('stg_contracts_metadata') }}
),

source_code as (
    select *
    from {{ ref('stg_contracts_source_code') }}
),

creator as (
    select *
    from {{ ref('stg_contracts_creator') }}
),

contracts as (
    select contract_address, chain_id from metadata

    union

    select contract_address, chain_id from source_code

    union

    select contract_address, chain_id from creator
),

enriched as (
    select
        c.contract_address,
        c.chain_id,

        m.token_name,
        m.token_symbol,
        m.token_decimals,
        m.token_logo,

        s.contract_name,
        s.compiler_version,
        s.compiler_type,
        s.license_type,
        s.proxy,
        s.implementation,
        s.similar_match,

        case
            when nullif(trim(s.source_code), '') is not null
                and s.abi is not null
                and s.abi != 'Contract source code not verified'
            then true
            else false
        end as is_source_verified,

        cr.contract_creator,
        cr.creation_tx_hash,

        m.loaded_at as metadata_loaded_at,
        s.loaded_at as source_code_loaded_at,
        cr.loaded_at as creator_loaded_at

    from contracts c

    left join metadata m
        on c.contract_address = m.contract_address
        and c.chain_id = m.chain_id

    left join source_code s
        on c.contract_address = s.contract_address
        and c.chain_id = s.chain_id

    left join creator cr
        on c.contract_address = cr.contract_address
        and c.chain_id = cr.chain_id
)

select * from enriched