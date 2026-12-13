
import streamlit as st

from utils.database import run_query


st.title("Token Analysis")
st.caption(
    "Explore ERC-20 contracts, token activity and authenticity indicators."
)

# Summary

# Summary
summary = run_query("""
    SELECT
        COUNT(*) AS total_tokens,
        COUNT(*) FILTER (
            WHERE authenticity_status = 'OFFICIAL'
        ) AS official_tokens,
        COUNT(*) FILTER (
            WHERE authenticity_status = 'UNMATCHED'
        ) AS unmatched_tokens,
        COUNT(*) FILTER (
            WHERE COALESCE(is_source_verified, FALSE)
        ) AS source_code_available
    FROM main.mart_token_risk
""").iloc[0]

c1, c2, c3, c4 = st.columns(4)

c1.metric("Total Tokens", f"{summary['total_tokens']:,}")
c2.metric("Official", f"{summary['official_tokens']:,}")
c3.metric("Unmatched", f"{summary['unmatched_tokens']:,}")
c4.metric("Source Code Available", f"{summary['source_code_available']:,}")

st.caption(
    "Source code availability indicates that contract source code was found. "
    "It does not represent a security audit."
)

st.divider()

# Filters
st.subheader("Contract Explorer")

search = st.text_input(
    "Search token",
    placeholder="Token name, symbol or contract address..."
)

status = st.selectbox(
    "Authenticity status",
    ["All", "OFFICIAL", "UNMATCHED"]
)

sort_by = st.selectbox(
    "Sort by",
    [
        "Transfer count",
        "Unique senders",
        "Unique receivers"
    ]
)

sort_columns = {
    "Transfer count": "num_transfers",
    "Unique senders": "unique_senders",
    "Unique receivers": "unique_receivers"
}


limit = st.selectbox("Rows to display", [25, 50, 100, 250], index=1)

# Query construction
sql = """
    SELECT
        contract_address,
        token_name,
        token_symbol,
        authenticity_status,
        COALESCE(is_source_verified, FALSE) AS is_source_verified,
        num_transfers,
        unique_senders,
        unique_receivers,
        first_transfer_at,
        last_transfer_at
    FROM main.mart_token_risk
    WHERE 1 = 1
"""

params = []

if status != "All":
    sql += " AND authenticity_status = ?"
    params.append(status)

if search.strip():
    sql += """
        AND (
            token_name ILIKE ?
            OR token_symbol ILIKE ?
            OR contract_address ILIKE ?
        )
    """
    search_term = f"%{search.strip()}%"
    params.extend([search_term, search_term, search_term])

sql += f" ORDER BY {sort_columns[sort_by]} DESC NULLS LAST LIMIT ?"
params.append(limit)

tokens = run_query(sql, tuple(params))

st.caption(f"Showing {len(tokens):,} contracts")

# Token table
if tokens.empty:
    st.info("No tokens match the selected filters.")
    st.stop()

display_columns = [
    "token_name",
    "token_symbol",
    "authenticity_status",
    "num_transfers",
    "unique_senders",
    "unique_receivers",
    "is_source_verified"
]

event = st.dataframe(
    tokens[display_columns],
    width="stretch",
    hide_index=True,
    on_select="rerun",
    selection_mode="single-row",
    column_config={
        "token_name": "Token",
        "token_symbol": "Symbol",
        "authenticity_status": "Authenticity",
        "num_transfers": st.column_config.NumberColumn(
            "Transfer Events",
            format="%d"
        ),
        "unique_senders": st.column_config.NumberColumn(
            "Senders",
            format="%d"
        ),
        "unique_receivers": st.column_config.NumberColumn(
            "Receivers",
            format="%d"
        ),
        "is_source_verified": st.column_config.CheckboxColumn(
            "Source verified"
        )
    }
)

# Selected token details
if event.selection.rows:
    selected_index = event.selection.rows[0]
    selected = tokens.iloc[selected_index]

    st.divider()
    st.subheader("Contract Details")

    st.markdown(f"**{selected['token_name']} ({selected['token_symbol']})**")

    st.code(selected["contract_address"], language=None)

    c1, c2, c3 = st.columns(3)

    c1.metric("Transfer Events", f"{selected['num_transfers']:,}")
    c2.metric("Unique Senders", f"{selected['unique_senders']:,}")
    c3.metric("Unique Receivers", f"{selected['unique_receivers']:,}")

    st.markdown("**Contract indicators**")

    c1, c2, c3 = st.columns(3)

    
    authenticity = selected["authenticity_status"]

    if authenticity == "OFFICIAL":
        reference_status = "Matched"
    elif authenticity == "UNMATCHED":
        reference_status = "Unmatched"
    else:
        reference_status = "Unknown"

    c1.write(f"Official reference: **{reference_status}**")

    c2.write(
        "Source code available: "
        + ("Yes" if selected["is_source_verified"] else "No")
    )


    st.caption(
        "Official reference matching and source code availability are "
        "independent indicators. Source code availability does not imply "
        "that a contract has been audited or is safe. Unmatched contracts "
        "are not necessarily malicious."
    )

    st.markdown("**Recent transfers for this contract**")
    st.caption(
        "Transfer values are denominated in the respective token units, "
        "not USD."
    )

    transfers = run_query("""
        SELECT
            block_timestamp,
            tx_hash,
            from_address,
            to_address,
            value,
            asset
        FROM main.fct_transfers
        WHERE contract_address = ?
        ORDER BY block_timestamp DESC
        LIMIT 20
    """, (selected["contract_address"],))

    if not transfers.empty:
        st.dataframe(
            transfers,
            width="stretch",
            hide_index=True,
            column_config={
                "block_timestamp": "Timestamp",
                "tx_hash": "Transaction Hash",
                "from_address": "From",
                "to_address": "To",
                "value": st.column_config.NumberColumn(
                    "Value",
                    format="%.6f"
                ),
                "asset": "Asset"
            }
        )   
    else:
        st.info("No transfer events found for this contract.")
