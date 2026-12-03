with source as (
    select
        *
    from {{ source('raw', 'raw_contracts_metadata') }}
),
cleaned as (
    select
        contract_address,
        token_name,
        token_symbol,
        token_decimals,
        token_logo,
        chain_id,
        loaded_at
    from source
)

select * from cleaned