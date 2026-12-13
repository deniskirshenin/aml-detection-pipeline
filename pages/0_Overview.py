
import streamlit as st

from utils.database import run_query


st.markdown("""
<div style="display:flex; align-items:center; gap:14px;">
    <div style="
        background:#DDF3EF;
        color:#168C88;
        width:48px;
        height:48px;
        border-radius:14px;
        display:flex;
        align-items:center;
        justify-content:center;
        font-size:25px;
    ">◈</div>
    <div>
        <div style="color:#102A43;font-size:28px;font-weight:750;">
            AML Monitoring
        </div>
        <div style="color:#627D98;font-size:13px;">
            Ethereum Network · Transaction Intelligence
        </div>
    </div>
</div>
""", unsafe_allow_html=True)

st.write("")

overview = run_query("""
    SELECT
        (SELECT COUNT(*) FROM main.fct_transfers) AS total_transfers,
        (SELECT COUNT(DISTINCT tx_hash) FROM main.fct_transfers)
            AS unique_transactions,
        (SELECT COUNT(*) FROM main.dim_addresses) AS unique_addresses,
        (SELECT COUNT(*) FROM main.dim_tokens) AS total_tokens
""").iloc[0]

c1, c2, c3, c4 = st.columns(4)

c1.metric("Transfer Events", f"{overview['total_transfers']:,}")
c2.metric("Unique Transactions", f"{overview['unique_transactions']:,}")
c3.metric("Unique Addresses", f"{overview['unique_addresses']:,}")
c4.metric("Tokens Analyzed", f"{overview['total_tokens']:,}")

st.divider()

st.subheader("Token Authenticity")
st.caption("Contract classification against the official token reference.")
st.caption(
    "Unmatched contracts were not found in the official token reference. "
    "This status does not establish fraudulent activity."
)
token_data = run_query("""
    SELECT
        COUNT(*) AS total_tokens,
        COUNT(*) FILTER (
            WHERE authenticity_status = 'OFFICIAL'
        ) AS official,
        COUNT(*) FILTER (
            WHERE authenticity_status = 'UNMATCHED'
        ) AS unmatched,
        COUNT(*) FILTER (
            WHERE authenticity_status IS NULL
               OR authenticity_status NOT IN ('OFFICIAL', 'UNMATCHED')
        ) AS other_status
    FROM main.mart_token_risk
""").iloc[0]

official = int(token_data["official"])
unmatched = int(token_data["unmatched"])
total_tokens = int(token_data["total_tokens"])
other_status = int(token_data["other_status"])

official_pct = official / total_tokens * 100 if total_tokens else 0
unmatched_pct = unmatched / total_tokens * 100 if total_tokens else 0

c1, c2 = st.columns(2)

with c1:
    st.markdown(f"""
    <div style="background:#E5F4F0;border:1px solid #C8E7E2;
                border-radius:16px;padding:24px;">
        <div style="color:#168C88;font-weight:700;font-size:13px;">
            ✓ OFFICIAL
        </div>
        <div style="color:#102A43;font-size:36px;font-weight:750;
                    margin:12px 0 4px;">{official:,}</div>
        <div style="color:#456B67;font-size:13px;">
            Matched to official token reference
        </div>
        <div style="color:#168C88;font-weight:600;margin-top:16px;">
            {official_pct:.2f}% of tokens
        </div>
    </div>
    """, unsafe_allow_html=True)

with c2:
    st.markdown(f"""
    <div style="background:#FFF4E2;border:1px solid #F0DFC0;
                border-radius:16px;padding:24px;">
        <div style="color:#A87525;font-weight:700;font-size:13px;">
            ◈ UNMATCHED
        </div>
        <div style="color:#102A43;font-size:36px;font-weight:750;
                    margin:12px 0 4px;">{unmatched:,}</div>
        <div style="color:#806641;font-size:13px;">
            Not found in official reference
        </div>
        <div style="color:#A87525;font-weight:600;margin-top:16px;">
            {unmatched_pct:.2f}% of tokens
        </div>
    </div>
    """, unsafe_allow_html=True)

st.caption(
    "Unmatched contracts are not necessarily malicious. "
    "They require additional verification."
)

st.divider()

st.subheader("Address Activity Indicators")

activity = run_query("""
    SELECT
        COUNT(*) AS total_addresses,
        COUNT(*) FILTER (WHERE is_high_activity) AS high_activity,
        COUNT(*) FILTER (WHERE is_concentrated_activity)
            AS concentrated_activity
    FROM main.mart_address_risk
""").iloc[0]

c1, c2 = st.columns(2)

c1.metric("High Activity Addresses", f"{activity['high_activity']:,}")
c2.metric(
    "Concentrated Activity Addresses",
    f"{activity['concentrated_activity']:,}"
)

total_addresses = int(activity["total_addresses"])

high_pct = (
    activity["high_activity"] / total_addresses * 100
    if total_addresses else 0
)

concentrated_pct = (
    activity["concentrated_activity"] / total_addresses * 100
    if total_addresses else 0
)

st.caption(
    f"High activity: {high_pct:.2f}% of addresses · "
    f"Concentrated activity: {concentrated_pct:.2f}% of addresses"
)

st.info(
    "These are heuristic activity indicators, not confirmed AML violations. "
    "The two indicators may overlap."
)
