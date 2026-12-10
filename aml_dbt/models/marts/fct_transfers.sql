
{{ config(materialized='table') }}

select
    unique_id,
    block_num,
    block_timestamp,
    tx_hash,
    from_address,
    to_address,
    contract_address,
    value,
    asset,
    token_decimals,
    category,
    raw_value,
    loaded_at
from {{ ref('stg_transfers') }}
