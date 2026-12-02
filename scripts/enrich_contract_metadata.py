
import os
import requests
import duckdb
import time

from dotenv import load_dotenv


load_dotenv()

# Configuration
API_KEY = os.getenv("ALCHEMY_API_KEY")
url = f"https://eth-mainnet.g.alchemy.com/v2/{API_KEY}"
if not API_KEY:
    raise ValueError("ALCHEMY_API_KEY is missing in .env")

con = duckdb.connect("data/raw_data.duckdb")

con.execute("DROP TABLE IF EXISTS raw_contracts_metadata")

con.execute("""
CREATE TABLE IF NOT EXISTS raw_contracts_metadata (
    contract_address VARCHAR,
    token_name VARCHAR,
    token_symbol VARCHAR,
    token_decimals INTEGER,
    token_logo VARCHAR,
    chain_id INTEGER,
    loaded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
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

    
    payload = {
        "jsonrpc": "2.0",
        "id": chain_id,
        "method": "alchemy_getTokenMetadata",
        "params": [contract_address]    
    }
    
    headers = {"Content-Type": "application/json"}

    try:
        response = requests.post(url, json=payload, headers=headers, timeout=15)
        response.raise_for_status()
        data = response.json()

    except requests.RequestException as e:
        print(f"Request error for {contract_address}: {e}")
        continue

    except ValueError as e:
        print(f"JSON parsing error for {contract_address}: {e}")
        continue

    if "result" in data and "error" not in data:

        contract_metadata = data["result"]
        rows = []

        rows.append((    
            contract_address,
            contract_metadata.get("name"),
            contract_metadata.get("symbol"),
            contract_metadata.get("decimals"),
            contract_metadata.get("logo"),
            chain_id
        ))

        con.executemany("""
        INSERT INTO raw_contracts_metadata (
            contract_address,
            token_name,
            token_symbol,
            token_decimals,
            token_logo,
            chain_id
        ) VALUES (?, ?, ?, ?, ?, ?)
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
