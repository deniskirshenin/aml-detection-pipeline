
{{ config(materialized='table') }}

with transfers as (
    select *
    from {{ ref('int_address_transfers_unstacked') }}
),

address_summary as (
    select
        address,
        count(distinct unique_id) as num_transfers,
        count(distinct counterparty_address) as unique_counterparties,
        min(block_timestamp) as first_seen_at,
        max(block_timestamp) as last_seen_at
    from transfers
    group by address
),

daily_activity as (
    select
        address,
        cast(block_timestamp as date) as activity_date,
        count(distinct unique_id) as daily_transfers
    from transfers
    where block_timestamp is not null
    group by address, cast(block_timestamp as date)
),

daily_summary as (
    select
        address,
        count(*) as active_days,
        max(daily_transfers) as max_daily_transfers,
        avg(daily_transfers) as avg_daily_transfers
    from daily_activity
    group by address
),

transfer_intervals as (
    select
        address,
        epoch(
            block_timestamp - lag(block_timestamp) over (
                partition by address
                order by block_timestamp, unique_id
            )
        ) as seconds_since_previous_transfer
    from transfers
    where block_timestamp is not null
),

interval_summary as (
    select
        address,
        avg(seconds_since_previous_transfer) as avg_seconds_between_transfers,
        min(seconds_since_previous_transfer) as min_seconds_between_transfers
    from transfer_intervals
    where seconds_since_previous_transfer is not null
    group by address
),

final as (
    select
        s.address,
        s.num_transfers,
        s.unique_counterparties,
        s.first_seen_at,
        s.last_seen_at,

        d.active_days,
        d.max_daily_transfers,
        d.avg_daily_transfers,

        i.avg_seconds_between_transfers,
        i.min_seconds_between_transfers,

        case
            when s.num_transfers >= 100 then true
            else false
        end as is_high_activity,

        case
            when s.num_transfers >= 20
                and s.unique_counterparties <= 3
            then true
            else false
        end as is_concentrated_activity

    from address_summary s

    left join daily_summary d
        on s.address = d.address

    left join interval_summary i
        on s.address = i.address
)

select *
from final
