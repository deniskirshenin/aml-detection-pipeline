
import os
import requests
import duckdb
import time

from dotenv import load_dotenv


load_dotenv()

# Configuration
API_KEY = os.getenv("ETHERSCAN_API_KEY")

if not API_KEY:
    raise ValueError("ETHERSCAN_API_KEY is missing in .env")

con = duckdb.connect("data/raw_data.duckdb")

con.execute("DROP TABLE IF EXISTS raw_contracts_source_code")

con.execute("""
CREATE TABLE raw_contracts_source_code (
    contract_name VARCHAR,
    source_code VARCHAR,
    abi VARCHAR,
    compiler_version VARCHAR,
    compiler_type VARCHAR,
    license_type VARCHAR,
    proxy VARCHAR,
    implementation VARCHAR,
    similar_match VARCHAR,
    contract_address VARCHAR,
    chain_id INTEGER,
    api_status VARCHAR,
    api_message VARCHAR,
    loaded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
)
""")

contract_address_list = [
    row[0]
    for row in con.execute("""
        SELECT DISTINCT contract_address
        FROM raw_alchemy_transfers
        WHERE contract_address IS NOT NULL
    """).fetchall()
]

TARGET_ROWS = len(contract_address_list)
total_inserted_rows = 0

chain_id = 1  # Ethereum Mainnet

for contract_address in contract_address_list:

    url = "https://api.etherscan.io/v2/api"

    params = {
        "chainid": chain_id,
        "module": "contract",
        "action": "getsourcecode",
        "address": contract_address,
        "apikey": API_KEY
    }

    try:
        response = requests.get(url, params=params, timeout=15)
        response.raise_for_status()
        data = response.json()

    except requests.RequestException as e:
        print(f"Request error for {contract_address}: {e}")
        continue

    except ValueError as e:
        print(f"JSON parsing error for {contract_address}: {e}")
        continue

    if data.get("status") == "1" and isinstance(data.get("result"), list):

        contracts_source_code = data["result"]
        rows = []

        for contract_source_code in contracts_source_code:

            rows.append((
                contract_source_code.get("ContractName"),
                contract_source_code.get("SourceCode"),
                contract_source_code.get("ABI"),
                contract_source_code.get("CompilerVersion"),
                contract_source_code.get("CompilerType"),
                contract_source_code.get("LicenseType"),
                contract_source_code.get("Proxy"),
                contract_source_code.get("Implementation"),
                contract_source_code.get("SimilarMatch"),
                contract_address,
                chain_id,
                data.get("status"),
                data.get("message")
            ))

        con.executemany("""
        INSERT INTO raw_contracts_source_code (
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
            api_message
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, rows)

        total_inserted_rows += len(rows)

        print(
            f"Loaded {contract_address}. "
            f"Total: {total_inserted_rows:,} / {TARGET_ROWS:,}"
        )

    else:
        print(f"API error for {contract_address}: {data}")

    time.sleep(0.4)

print(f"Finished. Total inserted rows: {total_inserted_rows:,}")

con.close()
