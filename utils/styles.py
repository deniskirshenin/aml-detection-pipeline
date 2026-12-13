
import streamlit as st


def apply_styles():
    st.markdown("""
    <style>
        /* -------------------------------------------------
           DESIGN TOKENS
        ------------------------------------------------- */

        :root {
            --navy: #102A43;
            --navy-soft: #243B53;
            --teal: #168C88;
            --teal-dark: #117570;
            --blue: #5B8DEF;
            --mint: #DDF3EF;

            --background: #F4F7FA;
            --surface: #FFFFFF;
            --border: #E4EBF2;

            --text-primary: #243B53;
            --text-secondary: #627D98;

            --amber: #D6A34A;
            --amber-bg: #FFF4E2;
        }

        /* -------------------------------------------------
           APP LAYOUT
        ------------------------------------------------- */

        .stApp {
            background: var(--background);
            color: var(--text-primary);
        }

        .block-container {
            max-width: 1440px;
            padding-top: 2rem;
            padding-bottom: 3rem;
        }

        /* -------------------------------------------------
           TYPOGRAPHY
        ------------------------------------------------- */

        h1, h2, h3 {
            color: var(--navy) !important;
            letter-spacing: -0.4px;
        }

        h1 {
            font-size: 2rem !important;
            font-weight: 750 !important;
        }

        h2 {
            font-size: 1.4rem !important;
            font-weight: 700 !important;
        }

        h3 {
            font-size: 1.1rem !important;
            font-weight: 650 !important;
        }

        p, label, .stMarkdown {
            color: var(--text-primary);
        }

        /* -------------------------------------------------
           PAGE HEADER
        ------------------------------------------------- */

        .page-header {
            margin-bottom: 1.8rem;
        }

        .page-header h1 {
            margin-bottom: 0.35rem;
        }

        .page-header p {
            color: var(--text-secondary);
            font-size: 0.95rem;
            margin-top: 0;
        }

        .section-caption {
            color: var(--text-secondary);
            font-size: 0.88rem;
            margin-top: -10px;
            margin-bottom: 18px;
        }

        /* -------------------------------------------------
           METRIC CARDS
        ------------------------------------------------- */

        div[data-testid="stMetric"] {
            background: var(--surface);
            border: 1px solid var(--border);
            border-radius: 16px;
            padding: 20px;
            box-shadow: 0 3px 12px rgba(16, 42, 67, 0.035);
        }

        div[data-testid="stMetricLabel"] {
            color: var(--text-secondary) !important;
            font-size: 0.85rem;
            font-weight: 500;
        }

        div[data-testid="stMetricValue"] {
            color: var(--navy) !important;
            font-weight: 750 !important;
        }

        /* -------------------------------------------------
           SIDEBAR
        ------------------------------------------------- */

        section[data-testid="stSidebar"] {
            background: var(--surface);
            border-right: 1px solid var(--border);
        }

        section[data-testid="stSidebar"] [data-testid="stSidebarNav"] {
            padding-top: 1rem;
        }

        section[data-testid="stSidebar"] a {
            border-radius: 10px;
            transition: background 0.15s ease;
        }

        section[data-testid="stSidebar"] a:hover {
            background: #F0F5F8;
        }

        section[data-testid="stSidebar"] a[aria-current="page"] {
            background: var(--mint);
            color: var(--teal-dark);
            font-weight: 650;
        }

        /* -------------------------------------------------
           INPUTS
        ------------------------------------------------- */

        div[data-baseweb="input"] > div,
        div[data-baseweb="select"] > div,
        div[data-baseweb="textarea"] > div {
            border-radius: 10px;
            border-color: var(--border);
            background: var(--surface);
        }

        div[data-baseweb="input"] > div:focus-within,
        div[data-baseweb="select"] > div:focus-within,
        div[data-baseweb="textarea"] > div:focus-within {
            border-color: var(--teal);
            box-shadow: 0 0 0 1px var(--teal);
        }

        /* -------------------------------------------------
           BUTTONS
        ------------------------------------------------- */

        .stButton button {
            border-radius: 10px;
            font-weight: 600;
            transition: all 0.15s ease;
        }

        .stButton button[kind="primary"] {
            background: var(--teal);
            border-color: var(--teal);
            color: #FFFFFF;
        }

        .stButton button[kind="primary"]:hover {
            background: var(--teal-dark);
            border-color: var(--teal-dark);
        }

        /* -------------------------------------------------
           DATA TABLES
        ------------------------------------------------- */

        div[data-testid="stDataFrame"] {
            border: 1px solid var(--border);
            border-radius: 12px;
            overflow: hidden;
            background: var(--surface);
        }

        /* -------------------------------------------------
           ALERTS AND DIVIDERS
        ------------------------------------------------- */

        div[data-testid="stAlert"] {
            border-radius: 12px;
        }

        hr {
            border-color: var(--border);
        }

        /* -------------------------------------------------
           RESPONSIVE ADJUSTMENTS
        ------------------------------------------------- */

        @media (max-width: 768px) {
            .block-container {
                padding-top: 1.2rem;
                padding-bottom: 2rem;
            }

            h1 {
                font-size: 1.7rem !important;
            }

            div[data-testid="stMetric"] {
                padding: 14px;
            }
        }

    </style>
    """, unsafe_allow_html=True)
