
{{ config(materialized='table') }}

select
    c.contract_address,
    c.chain_id,
    c.token_name,
    c.token_symbol,
    c.token_decimals,
    c.token_logo,
    c.contract_name,
    c.is_source_verified,
    c.contract_creator,
    c.creation_tx_hash,
    a.authenticity_status,
    a.has_symbol_impersonation,
    a.has_name_impersonation
from {{ ref('int_contracts_enriched') }} c
left join {{ ref('int_token_authenticity') }} a
    on c.contract_address = a.contract_address
    and c.chain_id = a.chain_id
