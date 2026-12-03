{{ config(materialized='view') }}

with contracts as (
    select
        lower(contract_address) as contract_address,
        chain_id,
        token_name,
        token_symbol
    from {{ ref('int_contracts_enriched') }}
),

official_tokens as (
    select *
    from (
        values
            (
                1,
                'USDT',
                'Tether USD',
                '0xdac17f958d2ee523a2206206994597c13d831ec7'
            ),
            (
                1,
                'USDC',
                'USD Coin',
                '0xa0b86991c6218b36c1d19d4a2e9eb0ce3606eb48'
            ),
            (
                1,
                'WETH',
                'Wrapped Ether',
                '0xc02aaa39b223fe8d0a0e5c4f27ead9083c756cc2'
            )
    ) as t(chain_id, official_symbol, official_name, official_address)
),

classified as (
    select
        c.*,

        o.official_symbol,
        o.official_address,

        case
            when o.official_address is not null then true
            else false
        end as is_official_contract,

        case
            when o.official_address is null
                and upper(trim(c.token_symbol)) = o.official_symbol
            then true
            else false
        end as has_symbol_impersonation,

        case
            when o.official_address is null
                and lower(trim(c.token_name)) = lower(o.official_name)
            then true
            else false
        end as has_name_impersonation

    from contracts c

    left join official_tokens o
        on c.chain_id = o.chain_id and lower(c.contract_address) = o.official_address
),

final as (
    select
        *,

        case
            when is_official_contract then 'OFFICIAL'
            when has_symbol_impersonation or has_name_impersonation
                then 'IMPERSONATION_CANDIDATE'
            else 'UNMATCHED'
        end as authenticity_status

    from classified
)

select *
from final