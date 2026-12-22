#!/usr/bin/env python3
"""
Stock Analysis Dashboard
A web-based stock market analysis tool built with Streamlit.

All stock data and calculations are handled by the backend API.
This frontend is a pure UI that displays the results.
"""

import streamlit as st
from config import setup_page_config, setup_custom_css
from auth_manager import AuthManager
from dashboard import DashboardPage
from technical_analysis import TechnicalAnalysisPage
from paper_trading import PaperTradingPage
from market_scanner import MarketScannerPage
from trading_signals import TradingSignalsPage
from user_management import UserManagementPage
from settings import SettingsPage


class StockAnalysisApp:
    """Main application coordinator"""
    
    def __init__(self):
        self.session_state = st.session_state
        self.auth_manager = AuthManager(self.session_state)
        self.dashboard = DashboardPage(self.session_state)
        self.technical_analysis = TechnicalAnalysisPage(self.session_state)
        self.paper_trading = PaperTradingPage(self.session_state)
        self.market_scanner = MarketScannerPage(self.session_state)
        self.trading_signals = TradingSignalsPage(self.session_state)
        self.user_management = UserManagementPage(self.session_state)
        self.settings = SettingsPage(self.session_state)
        
    def main(self):
        """Main application entry point"""
        if not self.auth_manager.is_authenticated():
            self.auth_manager.show_login_page()
            return
        self._show_main_app()
    
    def _show_main_app(self):
        """Display main application UI"""
        # Header with user info and logout
        col1, col2, col3 = st.columns([3, 1, 1])
        with col1:
            st.markdown('<h1 class="main-header">📊 Stock Analysis Dashboard</h1>', unsafe_allow_html=True)
        with col2:
            if self.session_state.current_user:
                st.write(f"👤 **{self.session_state.current_user.get('username', 'User')}**")
        with col3:
            if st.button("🚪 Logout"):
                self.auth_manager.logout()
                st.rerun()
        
        # Sidebar navigation
        with st.sidebar:
            st.header("Navigation")
            page = st.selectbox("Choose a page:", [
                "🏠 Dashboard",
                "📈 Technical Analysis",
                "🎯 Paper Trading",
                "🔍 Market Scanner",
                "📊 Trading Signals",
                "👤 User Management",
                "⚙️ Settings"
            ])
        
        self._route_to_page(page)
    
    def _route_to_page(self, page: str):
        """Route to the appropriate page based on selection"""
        page_map = {
            "🏠 Dashboard": self.dashboard,
            "📈 Technical Analysis": self.technical_analysis,
            "🎯 Paper Trading": self.paper_trading,
            "🔍 Market Scanner": self.market_scanner,
            "📊 Trading Signals": self.trading_signals,
            "👤 User Management": self.user_management,
            "⚙️ Settings": self.settings
        }
        
        if page in page_map:
            page_map[page].show()


def main():
    """Application entry point"""
    setup_page_config()
    setup_custom_css()
    app = StockAnalysisApp()
    app.main()


if __name__ == "__main__":
    main() 