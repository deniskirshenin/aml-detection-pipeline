
import streamlit as st
import pandas as pd

from utils.database import run_query


st.markdown(
    """
    <div class="page-header">
        <h1>Transfer Explorer</h1>
        <p>Explore individual ERC-20 transfer events on Ethereum.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

# ---------------------------------------------------------
# 1. Dataset overview
# ---------------------------------------------------------

overview = run_query("""
    SELECT
        COUNT(*) AS total_transfers,
        COUNT(DISTINCT tx_hash) AS unique_transactions,
        COUNT(DISTINCT contract_address) AS unique_tokens,
        COUNT(DISTINCT from_address) AS unique_senders,
        COUNT(DISTINCT to_address) AS unique_receivers,
        MIN(block_timestamp) AS first_transfer,
        MAX(block_timestamp) AS last_transfer
    FROM main.fct_transfers
""")

stats = overview.iloc[0]

c1, c2, c3, c4, c5 = st.columns(5)

c1.metric("Transfer events", f"{stats['total_transfers']:,.0f}")
c2.metric("Transactions", f"{stats['unique_transactions']:,.0f}")
c3.metric("Tokens", f"{stats['unique_tokens']:,.0f}")
c4.metric("Senders", f"{stats['unique_senders']:,.0f}")
c5.metric("Receivers", f"{stats['unique_receivers']:,.0f}")

first_transfer = stats["first_transfer"]
last_transfer = stats["last_transfer"]

if pd.notna(first_transfer) and pd.notna(last_transfer):
    st.caption(
        f"Data coverage: {first_transfer} — {last_transfer}. "
        "A transaction may contain multiple transfer events. "
        "Sender and receiver counts are separate and may overlap."
    )

st.divider()

# ---------------------------------------------------------
# 2. Filters
# ---------------------------------------------------------

st.subheader("Filter transfers")

date_bounds = run_query("""
    SELECT
        CAST(MIN(block_timestamp) AS DATE) AS min_date,
        CAST(MAX(block_timestamp) AS DATE) AS max_date
    FROM main.fct_transfers
""").iloc[0]

min_date = date_bounds["min_date"]
max_date = date_bounds["max_date"]

with st.container():
    col1, col2 = st.columns(2)

    with col1:
        tx_search = st.text_input(
            "Transaction hash",
            placeholder="Search by transaction hash..."
        )

        address_search = st.text_input(
            "Wallet address",
            placeholder="Search sender or receiver..."
        )

    with col2:
        token_search = st.text_input(
            "Token",
            placeholder="Search by token name, symbol or contract..."
        )

        direction = st.selectbox(
            "Address direction",
            ["Any", "Sender", "Receiver"],
            help="Applied together with the wallet address filter."
        )

    col3, col4, col5 = st.columns([2, 1, 1])

    with col3:
        selected_dates = st.date_input(
            "Date range",
            value=(min_date, max_date),
            min_value=min_date,
            max_value=max_date,
        )

    with col4:
        min_value = st.number_input(
            "Minimum value",
            min_value=0.0,
            value=0.0,
            format="%.8f"
        )

    with col5:
        max_value = st.number_input(
            "Maximum value",
            min_value=0.0,
            value=0.0,
            format="%.8f",
            help="Leave at 0 to disable the upper limit."
        )

    limit = st.selectbox(
        "Maximum rows",
        [100, 250, 500, 1000],
        index=1
    )

st.caption(
    "Value is denominated in the token's native units, not USD. "
    "Values across different tokens are not directly comparable."
)

# ---------------------------------------------------------
# 3. Build query safely
# ---------------------------------------------------------

conditions = []
params = []

if tx_search.strip():
    conditions.append("LOWER(t.tx_hash) LIKE LOWER(?)")
    params.append(f"%{tx_search.strip()}%")

if address_search.strip():
    address_pattern = f"%{address_search.strip()}%"

    if direction == "Sender":
        conditions.append("LOWER(t.from_address) LIKE LOWER(?)")
        params.append(address_pattern)

    elif direction == "Receiver":
        conditions.append("LOWER(t.to_address) LIKE LOWER(?)")
        params.append(address_pattern)

    else:
        conditions.append(
            "(LOWER(t.from_address) LIKE LOWER(?) "
            "OR LOWER(t.to_address) LIKE LOWER(?))"
        )
        params.extend([address_pattern, address_pattern])

if token_search.strip():
    token_pattern = f"%{token_search.strip()}%"
    conditions.append(
        "(LOWER(COALESCE(m.token_name, '')) LIKE LOWER(?) "
        "OR LOWER(COALESCE(m.token_symbol, '')) LIKE LOWER(?) "
        "OR LOWER(t.asset) LIKE LOWER(?) "
        "OR LOWER(t.contract_address) LIKE LOWER(?))"
    )
    params.extend([token_pattern] * 4)

if isinstance(selected_dates, (tuple, list)) and len(selected_dates) == 2:
    start_date, end_date = selected_dates
    conditions.append("CAST(t.block_timestamp AS DATE) BETWEEN ? AND ?")
    params.extend([start_date, end_date])

if min_value > 0:
    conditions.append("t.value >= ?")
    params.append(min_value)

if max_value > 0:
    if max_value < min_value:
        st.error("Maximum value cannot be lower than minimum value.")
        st.stop()

    conditions.append("t.value <= ?")
    params.append(max_value)

where_clause = (
    "WHERE " + " AND ".join(conditions)
    if conditions else ""
)

sql = f"""
    SELECT
        t.unique_id,
        t.block_num,
        t.block_timestamp,
        t.tx_hash,
        t.from_address,
        t.to_address,
        t.asset,
        t.value,
        t.token_decimals,
        t.contract_address,
        COALESCE(m.token_name, t.asset) AS token_name,
        m.token_symbol,
        m.authenticity_status
    FROM main.fct_transfers t
    LEFT JOIN main.mart_token_risk m
        ON LOWER(t.contract_address) = LOWER(m.contract_address)
    {where_clause}
    ORDER BY t.block_timestamp DESC
    LIMIT ?
"""

params.append(limit)
transfers = run_query(sql, tuple(params))

# ---------------------------------------------------------
# 4. Results
# ---------------------------------------------------------

st.divider()
st.subheader("Transfer events")

st.caption(
    f"Showing {len(transfers):,} events "
    f"(maximum {limit:,} rows)."
)

st.caption(
    "Value represents token units, not USD. "
    "UNMATCHED indicates no match in the official-token reference."
)

if transfers.empty:
    st.info("No transfers match the selected filters.")

else:
    display_columns = [
        "block_timestamp",
        "tx_hash",
        "from_address",
        "to_address",
        "token_name",
        "token_symbol",
        "value",
        "authenticity_status",
    ]

    display_df = transfers[display_columns].copy()

    display_df = display_df.rename(columns={
        "block_timestamp": "Timestamp",
        "tx_hash": "Transaction hash",
        "from_address": "From",
        "to_address": "To",
        "token_name": "Token",
        "token_symbol": "Symbol",
        "value": "Value",
        "authenticity_status": "Authenticity",
    })

    event = st.dataframe(
        display_df,
        width="stretch",
        hide_index=True,
        height=430,
        on_select="rerun",
        selection_mode="single-row",
        column_config={
            "Timestamp": st.column_config.DatetimeColumn(
                "Timestamp",
                format="YYYY-MM-DD HH:mm:ss"
            ),
            "Transaction hash": st.column_config.TextColumn(
                "Transaction hash",
                width="medium"
            ),
            "From": st.column_config.TextColumn("From", width="medium"),
            "To": st.column_config.TextColumn("To", width="medium"),
            "Value": st.column_config.NumberColumn(
                "Value",
                format="%.8f"
            ),
        }
    )

    # -----------------------------------------------------
    # 5. Selected transfer details
    # -----------------------------------------------------

    selected_rows = event.selection.rows

    if selected_rows:
        selected = transfers.iloc[selected_rows[0]]

        st.divider()
        st.subheader("Transfer details")

        st.markdown("**Transaction hash**")
        st.code(str(selected["tx_hash"]), language=None)

        col1, col2 = st.columns(2)

        with col1:
            st.markdown("**Sender**")
            st.code(str(selected["from_address"]), language=None)

        with col2:
            st.markdown("**Receiver**")
            st.code(str(selected["to_address"]), language=None)

        st.markdown("**Token contract**")
        st.code(str(selected["contract_address"]), language=None)

        d1, d2, d3, d4 = st.columns(4)

        d1.metric("Token", str(selected["token_name"]))
        d2.metric(
            "Value",
            f"{selected['value']:,.8f}"
            if pd.notna(selected["value"]) else "N/A"
        )
        d3.metric(
            "Block",
            f"{selected['block_num']:,.0f}"
            if pd.notna(selected["block_num"]) else "N/A"
        )
        d4.metric(
            "Decimals",
            str(selected["token_decimals"])
            if pd.notna(selected["token_decimals"]) else "N/A"
        )

        st.caption(f"Timestamp: {selected['block_timestamp']}")

        authenticity = selected["authenticity_status"]

        if pd.notna(authenticity):
            st.caption(f"Token authenticity status: {authenticity}")

        st.caption(
            "UNMATCHED means the contract was not matched to the current "
            "official-token reference. It does not establish that a token is fraudulent."
        )
