import os
from pathlib import Path

import duckdb
import streamlit as st
from dotenv import load_dotenv

st.set_page_config(page_title="AML monitoring dashboard", page_icon="🛡️", layout="wide")

db = os.getenv("DUCKDB_DATABASE", "./data/raw_data.duckdb")
DB_PATH = Path(db)

TABLE = "main.dim_addresses_enriched"

if not DB_PATH.exists():
    st.error(f"Database not found: {DB_PATH}. Run `dbt build` first.")
    st.stop()


@st.cache_resource
def get_con():
    return duckdb.connect(str(DB_PATH), read_only=True)


@st.cache_data(ttl=600)
def get_summary():
    return get_con().cursor().execute(f"""
        SELECT
            count(*),
            count(*) FILTER (WHERE aml_risk_level = 'High'),
            count(*) FILTER (WHERE is_high_velocity_burst),
            count(*) FILTER (WHERE is_potential_structuring)
        FROM {TABLE}
        WHERE aml_risk_level != 'None'
    """).fetchone()


@st.cache_data(ttl=600)
def get_wallets(risk: str, limit: int):
    sql = f"SELECT * FROM {TABLE} WHERE aml_risk_level != 'None'"
    params = []
    if risk != "All":
        sql += " AND aml_risk_level = ?"
        params.append(risk)
    sql += " ORDER BY aml_risk_score DESC LIMIT ?"
    params.append(limit)
    return get_con().cursor().execute(sql, params).fetchdf()


@st.cache_data(ttl=600)
def get_score_distribution(risk: str):
    sql = f"SELECT aml_risk_score, count(*) AS wallets FROM {TABLE} WHERE aml_risk_level != 'None'"
    params = []
    if risk != "All":
        sql += " AND aml_risk_level = ?"
        params.append(risk)
    sql += " GROUP BY aml_risk_score ORDER BY aml_risk_score"
    return get_con().cursor().execute(sql, params).fetchdf()


st.title("🛡️ AML Transaction & Wallet Monitoring Dashboard")
st.markdown("Modern Data Stack demo: DuckDB + dbt + Streamlit for Blockchain Analytics.")

st.sidebar.header("Filters")
risk_filter = st.sidebar.selectbox("Filter by Risk Level", ["All", "High", "Medium", "Low"])
row_limit = st.sidebar.slider("Max rows in table", 100, 5000, 1000, step=100)

total, high, bursts, structuring = get_summary()
c1, c2, c3, c4 = st.columns(4)
c1.metric("Total Monitored Addresses", f"{total:,}")
c2.metric("High Risk Wallets", f"{high:,}")
c3.metric("High Velocity Bursts", f"{bursts:,}")
c4.metric("Potential Structuring", f"{structuring:,}")

st.divider()

st.subheader("📋 Wallet Risk Profiles & AML Scores")
df = get_wallets(risk_filter, row_limit)
if df.empty:
    st.info("No addresses match the selected filter.")
else:
    st.caption(f"Top {len(df):,} wallets by risk score")
    st.dataframe(df, use_container_width=True)

st.subheader("📊 Risk Score Distribution")
dist = get_score_distribution(risk_filter)
if not dist.empty:
    st.bar_chart(dist, x="aml_risk_score", y="wallets")