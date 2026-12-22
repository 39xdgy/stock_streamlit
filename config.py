"""Configuration settings for the Stock Analysis Dashboard"""

import streamlit as st


# Backend API base URL
API_BASE_URL = "http://localhost:8000/api/v1"


def setup_page_config():
    """Configure Streamlit page settings"""
    st.set_page_config(
        page_title="Stock Analysis Dashboard",
        page_icon="📊",
        layout="wide",
        initial_sidebar_state="expanded"
    )


def setup_custom_css():
    """Apply custom CSS styling to the app"""
    st.markdown("""
    <style>
        .main-header {
            font-size: 3rem;
            font-weight: bold;
            color: #1f77b4;
            text-align: center;
            margin-bottom: 2rem;
        }
        .metric-card {
            background-color: #f0f2f6;
            padding: 1rem;
            border-radius: 0.5rem;
            border-left: 4px solid #1f77b4;
        }
        .success-metric { border-left-color: #28a745; }
        .warning-metric { border-left-color: #ffc107; }
        .danger-metric { border-left-color: #dc3545; }
        .stButton > button {
            width: 100%;
            border-radius: 0.5rem;
        }
    </style>
    """, unsafe_allow_html=True) 