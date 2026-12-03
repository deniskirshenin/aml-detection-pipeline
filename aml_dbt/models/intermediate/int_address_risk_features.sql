{{ config(materialized='view') }}

with address_summary as (
    select * from {{ ref('int_address_summary') }}
),

address_features as (
    select
        address,
        contract_address,
        asset,

        num_transfers,
        outgoing_transfers,
        incoming_transfers,
        unique_counterparties,

        total_outgoing_value,
        total_incoming_value,

        case when num_transfers > 0 then (incoming_transfers * 1.0) / num_transfers else 0 end as incoming_ratio,
        case when num_transfers > 0 then (outgoing_transfers * 1.0) / num_transfers else 0 end as outgoing_ratio, 

        case when num_transfers >= 100 then true else false end as is_high_activity,
        case when num_transfers >= 20 and unique_counterparties <= 3 then true else false end as is_concentrated_activity
    from address_summary
)

select * from address_features