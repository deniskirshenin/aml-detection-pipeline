with source as (
    select
        *
    from {{ source('raw', 'raw_contracts_source_code') }}
),

cleaned as (
    select
        contract_name,
        source_code,
        abi,
        compiler_version,
        compiler_type,
        license_type,
        proxy,
        implementation,
        similar_match,
        contract_address,
        chain_id,
        api_status,
        api_message,
        loaded_at
    from source
)


select * from cleaned

