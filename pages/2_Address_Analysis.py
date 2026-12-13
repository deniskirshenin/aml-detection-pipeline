
import streamlit as st

from utils.database import run_query


st.title("Address Analysis")
st.caption(
    "Explore wallet activity, transaction patterns and counterparty relationships."
)

# --------------------------------------------------
# 1. ADDRESS OVERVIEW
# --------------------------------------------------

summary = run_query("""
    SELECT
        COUNT(*) AS total_addresses,
        COUNT(*) FILTER (
            WHERE is_high_activity
        ) AS high_activity,
        COUNT(*) FILTER (
            WHERE is_concentrated_activity
        ) AS concentrated_activity,
        AVG(num_transfers) AS avg_transfers
    FROM main.mart_address_risk
""").iloc[0]

c1, c2, c3, c4 = st.columns(4)

c1.metric(
    "Total Addresses",
    f"{summary['total_addresses']:,}"
)

c2.metric(
    "High Activity",
    f"{summary['high_activity']:,}"
)

c3.metric(
    "Concentrated Activity",
    f"{summary['concentrated_activity']:,}"
)

c4.metric(
    "Avg. Transfer Events",
    f"{summary['avg_transfers']:,.1f}"
)

st.divider()


# --------------------------------------------------
# 2. ADDRESS EXPLORER
# --------------------------------------------------

st.subheader("Wallet Explorer")
st.caption(
    "Search and filter addresses by their transfer activity "
    "and behavioral indicators."
)

search = st.text_input(
    "Search wallet address",
    placeholder="Enter full or partial Ethereum address..."
)

activity_filter = st.selectbox(
    "Activity indicators",
    [
        "All addresses",
        "High activity",
        "Concentrated activity",
        "Both indicators"
    ]
)

sort_by = st.selectbox(
    "Sort addresses by",
    [
        "Transfer Events",
        "Unique counterparties",
        "Active days",
        "Maximum daily transfers"
    ]
)

sort_columns = {
    "Transfer Events": "num_transfers",
    "Unique counterparties": "unique_counterparties",
    "Active days": "active_days",
    "Maximum daily transfers": "max_daily_transfers"
}

limit = st.selectbox(
    "Rows to display",
    [25, 50, 100, 250],
    index=1
)

sql = """
    SELECT
        address,
        num_transfers,
        unique_counterparties,
        active_days,
        max_daily_transfers,
        avg_daily_transfers,
        is_high_activity,
        is_concentrated_activity,
        first_seen_at,
        last_seen_at
    FROM main.mart_address_risk
    WHERE 1 = 1
"""

params = []

if search.strip():
    sql += " AND address ILIKE ?"
    params.append(f"%{search.strip()}%")

if activity_filter == "High activity":
    sql += " AND is_high_activity = TRUE"

elif activity_filter == "Concentrated activity":
    sql += " AND is_concentrated_activity = TRUE"

elif activity_filter == "Both indicators":
    sql += """
        AND is_high_activity = TRUE
        AND is_concentrated_activity = TRUE
    """

sql += f"""
    ORDER BY {sort_columns[sort_by]} DESC NULLS LAST
    LIMIT ?
"""

params.append(limit)

addresses = run_query(sql, tuple(params))

st.caption(f"Showing {len(addresses):,} addresses")

if addresses.empty:
    st.info("No addresses match the selected filters.")
    st.stop()

event = st.dataframe(
    addresses,
    width="stretch",
    hide_index=True,
    on_select="rerun",
    selection_mode="single-row",
    column_config={
        "address": "Wallet Address",
        "num_transfers": st.column_config.NumberColumn(
            "Transfer Events",
            format="%d"
        ),
        "unique_counterparties": st.column_config.NumberColumn(
            "Counterparties",
            format="%d"
        ),
        "active_days": st.column_config.NumberColumn(
            "Active Days",
            format="%d"
        ),
        "max_daily_transfers": st.column_config.NumberColumn(
            "Max Daily Transfers",
            format="%d"
        ),
        "avg_daily_transfers": st.column_config.NumberColumn(
            "Avg Daily Transfers",
            format="%.1f"
        ),
        "is_high_activity": "High Activity",
        "is_concentrated_activity": "Concentrated",
        "first_seen_at": "First Seen",
        "last_seen_at": "Last Seen"
    }
)


# --------------------------------------------------
# 3. SELECTED WALLET PROFILE
# --------------------------------------------------

if event.selection.rows:

    selected_index = event.selection.rows[0]
    selected = addresses.iloc[selected_index]
    address = selected["address"]

    st.divider()
    st.subheader("Wallet Profile")

    st.code(address, language=None)

    # Activity metrics
    c1, c2, c3, c4 = st.columns(4)

    c1.metric(
        "Transfer Events",
        f"{selected['num_transfers']:,}"
    )

    c2.metric(
        "Counterparties",
        f"{selected['unique_counterparties']:,}"
    )

    c3.metric(
        "Active Days",
        f"{selected['active_days']:,}"
    )

    c4.metric(
        "Max Daily Transfers",
        f"{selected['max_daily_transfers']:,}"
    )

    # Behavioral Indicators
    st.markdown("**Behavioral Indicators**")

    c1, c2 = st.columns(2)

    with c1:
        if selected["is_high_activity"]:
            st.warning(
                "High activity: address meets the configured "
                "transaction frequency threshold."
            )
        else:
            st.info("High activity threshold not reached.")

    with c2:
        if selected["is_concentrated_activity"]:
            st.warning(
                "Concentrated activity: address meets the configured "
                "counterparty concentration threshold."
            )
        else:
            st.info("Concentration threshold not reached.")

    st.caption(
        "These indicators are heuristic rules, not confirmed AML violations."
    )

    st.markdown(
        f"First seen: {selected['first_seen_at']}  ·  "
        f"Last seen: {selected['last_seen_at']}"
    )

    st.divider()

    # --------------------------------------------------
    # 4. ACTIVITY OVER TIME
    # --------------------------------------------------

    st.subheader("Activity Over Time")

    daily_activity = run_query("""
        SELECT
            activity_date,
            COUNT(*) FILTER (
                WHERE direction = 'INCOMING'
            ) AS incoming_events,
            COUNT(*) FILTER (
                WHERE direction = 'OUTGOING'
            ) AS outgoing_events
        FROM (
            SELECT
                CAST(block_timestamp AS DATE) AS activity_date,
                'OUTGOING' AS direction,
                unique_id
            FROM main.fct_transfers
            WHERE from_address = ?

            UNION ALL

            SELECT
                CAST(block_timestamp AS DATE) AS activity_date,
                'INCOMING' AS direction,
                unique_id
            FROM main.fct_transfers
            WHERE to_address = ?
        ) wallet_activity
        GROUP BY activity_date
        ORDER BY activity_date
    """, (address, address))

    if not daily_activity.empty:
        st.bar_chart(
            daily_activity,
            x="activity_date",
            y=["incoming_events", "outgoing_events"],
            width="stretch"
        )

        st.caption(
            "Daily activity is based on the available dataset time range. "
            "The current sample covers less than one full day."
        )
    else:
        st.info("No daily activity data available.")

    st.divider()

    # --------------------------------------------------
    # 5. TOP COUNTERPARTIES
    # --------------------------------------------------

    st.subheader("Top Counterparties")

    counterparties = run_query("""
        SELECT
            counterparty,
            COUNT(*) AS transfer_events,
            COUNT(DISTINCT contract_address) AS unique_tokens
        FROM (
            SELECT
                to_address AS counterparty,
                contract_address
            FROM main.fct_transfers
            WHERE from_address = ?

            UNION ALL

            SELECT
                from_address AS counterparty,
                contract_address
            FROM main.fct_transfers
            WHERE to_address = ?
        ) interactions
        WHERE counterparty IS NOT NULL
          AND counterparty != ?
        GROUP BY counterparty
        ORDER BY transfer_events DESC
        LIMIT 10
    """, (address, address, address))

    if not counterparties.empty:
        st.dataframe(
            counterparties,
            width="stretch",
            hide_index=True,
            column_config={
                "counterparty": "Counterparty Address",
                "transfer_events": st.column_config.NumberColumn(
                    "Transfer Events",
                    format="%d"
                ),
                "unique_tokens": st.column_config.NumberColumn(
                    "Unique Tokens",
                    format="%d"
                )
            }
        )
    else:
        st.info("No counterparties found.")

    st.divider()

    # --------------------------------------------------
    # 6. TRANSFER HISTORY
    # --------------------------------------------------

    st.subheader("Transfer History")

    transfers = run_query("""
        SELECT
            block_timestamp,
            tx_hash,
            CASE
                WHEN from_address = ? THEN 'OUTGOING'
                ELSE 'INCOMING'
            END AS direction,
            from_address,
            to_address,
            asset,
            value
        FROM main.fct_transfers
        WHERE from_address = ?
           OR to_address = ?
        ORDER BY block_timestamp DESC
        LIMIT 50
    """, (address, address, address))

    st.caption("Latest 50 transfer events involving this address.")
    st.caption("Transfer values are denominated in token units, not USD.")

    if not transfers.empty:
        st.dataframe(
            transfers,
            width="stretch",
            hide_index=True,
            column_config={
                "block_timestamp": "Timestamp",
                "tx_hash": "Transaction Hash",
                "direction": "Direction",
                "from_address": "From",
                "to_address": "To",
                "asset": "Token",
                "value": st.column_config.NumberColumn(
                    "Value",
                    format="%.6f"
                )
            }
        )
    else:
        st.info("No transfers found.")

else:
    st.info(
        "Select a wallet from the table above to view its profile and activity."
    )
