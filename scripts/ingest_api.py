import requests
import os
from dotenv import load_dotenv
import duckdb

load_dotenv()  # Load environment variables from .env file

api_key = os.getenv("ALCHEMY_API_KEY")
url = f"https://eth-mainnet.g.alchemy.com/v2/{api_key}"

os.makedirs("data", exist_ok=True)

con = duckdb.connect("data/raw_data.duckdb")

con.execute("""DROP TABLE IF EXISTS raw_alchemy_transfers""")

con.execute("""
CREATE TABLE IF NOT EXISTS raw_alchemy_transfers (
    unique_id VARCHAR PRIMARY KEY,
    block_num BIGINT,
    block_timestamp TIMESTAMP,
    tx_hash VARCHAR,
    from_address VARCHAR,
    to_address VARCHAR,
    value VARCHAR,
    asset VARCHAR,
    category VARCHAR,
    contract_address VARCHAR,
    token_decimals INTEGER,
    raw_value VARCHAR,
    loaded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
)
""")

TARGET_ROWS = 1_000_000

total_inserted_rows = con.execute("SELECT COUNT(*) FROM raw_alchemy_transfers").fetchone()[0]

headers = {"Content-Type": "application/json"}

payload = {
    "jsonrpc": "2.0",
    "id": 1,
    "method": "alchemy_getAssetTransfers",
    "params": [
        {
            "fromBlock": "0x1000000",
            "toBlock": "latest",
            "excludeZeroValue": True,
            "withMetadata": True,
            "category": ["erc20"],
            "order": "desc",
            "maxCount": "0x3e8"  # 1000 in hex
        }
    ]
}

page_key = None

while total_inserted_rows < TARGET_ROWS:
  if page_key:
    payload["params"][0]["pageKey"] = page_key

  try:
    response = requests.post(url, json=payload, headers=headers, timeout=30)
    data = response.json()
  except Exception as e:
    print(f"Error fetching API data: {e}")
    break

  if "result" in data and "transfers" in data["result"]:
    transfers = data["result"]["transfers"]
    if not transfers:
      print("Blockchain data is empty. No more transfers to fetch.")
      break

    rows = []
    for t in transfers:
      rows.append((
          t.get("uniqueId"),
          t.get("blockNum"),
          t.get('metadata', {}).get('blockTimestamp', {}),
          t.get("hash"),
          t.get("from"),
          t.get("to"),
          t.get("value"),
          t.get("asset"),
          t.get("category"),
          t.get("rawContract", {}).get("address"),
          t.get("rawContract", {}).get("decimal"),
          t.get("rawContract", {}).get("value"),
      ))

    con.executemany(
        """
            INSERT INTO raw_alchemy_transfers (unique_id, block_num, block_timestamp, tx_hash, from_address, to_address, value, asset, category, contract_address, token_decimals, raw_value)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        rows,
    )

    total_inserted_rows += len(rows)
    print(f"Loaded. Total in database: {total_inserted_rows:,} / {TARGET_ROWS:,}")

    page_key = data["result"].get("pageKey")
    if not page_key:
      print("Alchemy pagination completed (pageKey is missing).")
      break
  else:
    print("Error in API response    :", data)
    break


con.close()

print(f"Loaded. Total in database: {total_inserted_rows:,} rows.")