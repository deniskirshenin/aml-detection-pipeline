{{ config(materialized='view') }}

with transfers as (
    select *
    from {{ ref('int_address_transfers_unstacked') }}
    where block_timestamp is not null
),

daily_activity as (
    select
        address,
        contract_address,
        asset,
        cast(block_timestamp as date) as activity_date,
        count(distinct unique_id) as daily_transfers
    from transfers
    group by
        address,
        contract_address,
        asset,
        cast(block_timestamp as date)
),

daily_summary as (
    select
        address,
        contract_address,
        asset,
        count(*) as active_days,
        max(daily_transfers) as max_daily_transfers,
        avg(daily_transfers) as avg_daily_transfers
    from daily_activity
    group by
        address,
        contract_address,
        asset
),

transfer_intervals as (
    select
        address,
        contract_address,
        asset,
        epoch(
            block_timestamp - lag(block_timestamp) over (
                partition by address, contract_address, asset
                order by block_timestamp, unique_id
            )
        ) as seconds_since_previous_transfer
    from transfers
),

interval_summary as (
    select
        address,
        contract_address,
        asset,
        avg(seconds_since_previous_transfer) as avg_seconds_between_transfers,
        min(seconds_since_previous_transfer) as min_seconds_between_transfers
    from transfer_intervals
    where seconds_since_previous_transfer is not null
    group by
        address,
        contract_address,
        asset
)

select
    d.address,
    d.contract_address,
    d.asset,
    d.active_days,
    d.max_daily_transfers,
    d.avg_daily_transfers,
    i.avg_seconds_between_transfers,
    i.min_seconds_between_transfers
from daily_summary d
left join interval_summary i
    on d.address = i.address
    and d.contract_address = i.contract_address
    and d.asset = i.asset