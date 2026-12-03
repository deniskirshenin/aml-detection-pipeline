with source as (
    select
        *
    from {{ source('raw', 'raw_alchemy_transfers') }}
),

cleaned as (
    select
        unique_id,
        block_num,
        block_timestamp,
        tx_hash,
        from_address,
        to_address,
        try_cast(value as decimal(38, 18)) as value,
        asset,
        category,
        contract_address,
        token_decimals,
        raw_value,
        loaded_at
    from source
)

select * from cleaned