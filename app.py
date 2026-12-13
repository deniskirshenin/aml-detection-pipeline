
from dotenv import load_dotenv
import streamlit as st

load_dotenv()

from utils.styles import apply_styles


st.set_page_config(
    page_title="AML Monitoring",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded"
)

apply_styles()

pages = {
    "MONITORING": [
        st.Page(
            "pages/0_Overview.py",
            title="Overview",
            icon=":material/dashboard:",
            default=True
        ),
    ],
    "INVESTIGATION": [
        st.Page(
            "pages/1_Token_Analysis.py",
            title="Token Analysis",
            icon=":material/token:"
        ),
        st.Page(
            "pages/2_Address_Analysis.py",
            title="Address Analysis",
            icon=":material/account_balance_wallet:"
        ),
        st.Page(
            "pages/3_Transfer_Explorer.py",
            title="Transfer Explorer",
            icon=":material/swap_horiz:"
        ),
    ]
}

navigation = st.navigation(pages, position="sidebar")
navigation.run()
