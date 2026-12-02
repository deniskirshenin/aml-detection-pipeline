from fastapi import FastAPI, HTTPException
import duckdb

app = FastAPI(title="AML Risk API", version="1.0")

def get_db():
    return duckdb.connect('data/raw_data.duckdb', read_only=True)

@app.get("/")
def home():
    return {"status": "AML API is running", "docs": "/docs"}

@app.get("/wallet/{address}")
def get_wallet_risk(address: str):
    conn = get_db()
    # Ищем адрес в нашей витрине dim_addresses_enriched
    query = """ 
        SELECT *
        FROM main.dim_addresses_enriched
        WHERE address = ?"""
    df = conn.execute(query, [address]).fetchdf()
    conn.close()
    
    if df.empty:
        raise HTTPException(status_code=404, detail="Wallet not found in AML database")
    
    # Возвращаем данные в виде JSON
    return df.to_dict(orient="records")[0]