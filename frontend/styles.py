import streamlit as st


def apply_theme() -> None:
    st.set_page_config(
        page_title="BTCPulse — PoW & Halving Simulator",
        page_icon="⛓️",
        layout="wide",
    )
    st.markdown(
        """
        <style>
        .stApp {
            background: radial-gradient(circle at 12% 12%, #171a2e 0%, #0b0d14 60%, #07080c 100%);
            color: #f3f4f6;
        }
        .block-card {
            background: rgba(255, 255, 255, 0.03);
            border: 1px solid rgba(255, 255, 255, 0.10);
            border-radius: 14px;
            padding: 16px;
            margin-bottom: 12px;
        }
        .block-valid {
            border-left: 4px solid #10b981;
        }
        .block-broken {
            border-left: 4px solid #f43f5e;
        }
        .hash-mono {
            font-family: monospace;
            font-size: 0.82rem;
            word-break: break-all;
            color: #93c5fd;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )
