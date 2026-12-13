
import os
from pathlib import Path

import duckdb
import streamlit as st


PROJECT_ROOT = Path(__file__).resolve().parent.parent


@st.cache_resource
def get_connection():
    db_path = Path(
        os.getenv("DUCKDB_DATABASE", "data/raw_data.duckdb")
    )

    if not db_path.is_absolute():
        db_path = PROJECT_ROOT / db_path

    if not db_path.exists():
        raise FileNotFoundError(f"DuckDB database not found: {db_path}")

    return duckdb.connect(str(db_path), read_only=True)


@st.cache_data(ttl=600)
def run_query(sql: str, params: tuple = ()):
    return get_connection().execute(sql, params).fetchdf()
