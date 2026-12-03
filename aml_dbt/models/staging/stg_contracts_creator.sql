with source as (
    select
        *
    from {{ source('raw', 'raw_contracts_creator') }}
),

cleaned as (
    select
        contract_address,
        contract_creator,
        creation_tx_hash,
        chain_id,
        api_status,
        api_message,
        loaded_at
    from source
)

select * from cleaned