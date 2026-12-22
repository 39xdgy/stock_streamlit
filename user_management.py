"""
User Management page for the Stock Analysis Dashboard
"""

import streamlit as st
import pandas as pd
import requests
from typing import Dict, Any, List, Optional
from config import API_BASE_URL

class UserManagementPage:
    """User Management page functionality"""
    
    def __init__(self, session_state):
        self.session_state = session_state
    
    def show(self):
        """Show the user management page"""
        st.header("👤 User Management")
        
        # Check if user is authenticated
        if not self.session_state.authenticated:
            st.error("Please login to access user management features.")
            return
        
        # User profile section
        self._show_user_profile()
        
        # Stock list management
        self._show_stock_list_management()
        
        # Trading strategies management
        self._show_strategy_management()
        
        # Account settings
        self._show_account_settings()
    
    def _show_user_profile(self):
        """Show user profile information"""
        st.subheader("👤 User Profile")
        
        # Get current user data
        user_data = self._get_current_user_data()
        
        if user_data:
            col1, col2 = st.columns(2)
            
            with col1:
                st.write(f"**Username:** {user_data.get('username', 'N/A')}")
                st.write(f"**Email:** {user_data.get('email', 'N/A')}")
                st.write(f"**Member Since:** {user_data.get('created_at', 'N/A')}")
            
            with col2:
                st.write(f"**Total Stocks:** {len(user_data.get('stock_list', []))}")
                st.write(f"**Total Strategies:** {len(user_data.get('strategies', []))}")
                st.write(f"**Last Login:** {user_data.get('last_login', 'N/A')}")
            
            # Profile picture placeholder
            st.image("https://via.placeholder.com/150x150/1f77b4/ffffff?text=👤", width=150)
        else:
            st.warning("Unable to load user profile data.")
    
    def _show_stock_list_management(self):
        """Show stock list management"""
        st.subheader("📊 Stock List Management")
        
        # Add refresh button
        col1, col2 = st.columns([1, 3])
        with col1:
            if st.button("🔄 Refresh", type="secondary"):
                st.rerun()
        with col2:
            st.info("💡 Click refresh to get the latest stock list data")
        
        # Get current stock list
        stock_list = self._get_user_stock_list()
        
        # Debug: Show what we got
        st.info(f"🔍 Debug: Fetched {len(stock_list)} stocks: {stock_list}")
        
        # Add new stock
        col1, col2 = st.columns([3, 1])
        with col1:
            new_stock = st.text_input("Add Stock Symbol:", placeholder="e.g., AAPL, TSLA, MSFT")
        with col2:
            if st.button("➕ Add Stock", type="primary"):
                if new_stock:
                    self._add_stock_to_list(new_stock.upper())
                else:
                    st.error("Please enter a stock symbol")
        
        # Display current stock list
        if stock_list:
            st.write(f"**Your Watchlist ({len(stock_list)} stocks):**")
            
            # Create a DataFrame for better display
            stock_data = []
            for stock in stock_list:
                stock_data.append({
                    "Symbol": stock,
                    "Actions": f"❌ Remove"
                })
            
            stock_df = pd.DataFrame(stock_data)
            
            # Display with remove buttons
            for i, stock in enumerate(stock_list):
                col1, col2, col3 = st.columns([1, 3, 1])
                with col1:
                    st.write(f"**{stock}**")
                with col2:
                    # Get current price (placeholder)
                    st.write("Loading price...")
                with col3:
                    if st.button(f"❌ Remove", key=f"remove_{stock}"):
                        self._remove_stock_from_list(stock)
                        st.rerun()
        else:
            st.info("No stocks in your watchlist. Add some stocks to get started!")
        
        # Bulk import
        with st.expander("📥 Bulk Import Stocks"):
            bulk_stocks = st.text_area(
                "Enter stock symbols (one per line):",
                placeholder="AAPL\nTSLA\nMSFT\nGOOGL\nAMZN",
                help="Enter multiple stock symbols, one per line"
            )
            
            if st.button("📥 Import Stocks"):
                if bulk_stocks:
                    symbols = [s.strip().upper() for s in bulk_stocks.split('\n') if s.strip()]
                    self._bulk_add_stocks(symbols)
                else:
                    st.error("Please enter stock symbols")
    
    def _show_strategy_management(self):
        """Show trading strategy management"""
        st.subheader("🎯 Trading Strategy Management")
        
        # Get current strategies
        strategies = self._get_user_strategies()
        
        # Create new strategy
        with st.expander("➕ Create New Strategy"):
            col1, col2 = st.columns(2)
            
            with col1:
                strategy_name = st.text_input("Strategy Name:", placeholder="e.g., RSI Momentum")
                buy_indicator = st.selectbox("Buy Signal:", ["rsi", "macd", "kdj"])
                initial_balance = st.number_input("Initial Balance ($):", min_value=1000, value=10000, step=1000)
            
            with col2:
                strategy_description = st.text_area("Description:", placeholder="Describe your strategy...")
                sell_indicator = st.selectbox("Sell Signal:", ["rsi", "macd", "kdj"])
                position_size = st.slider("Position Size (%):", min_value=10, max_value=100, value=50, step=10)
            
            if st.button("💾 Save Strategy"):
                if strategy_name:
                    self._save_strategy(strategy_name, strategy_description, buy_indicator, sell_indicator, initial_balance, position_size)
                else:
                    st.error("Please enter a strategy name")
        
        # Display current strategies
        if strategies:
            st.write(f"**Your Strategies ({len(strategies)}):**")
            
            for i, strategy in enumerate(strategies):
                with st.expander(f"🎯 {strategy.get('name', 'Unnamed Strategy')}"):
                    col1, col2 = st.columns(2)
                    
                    with col1:
                        st.write(f"**Description:** {strategy.get('description', 'No description')}")
                        st.write(f"**Buy Signal:** {strategy.get('buy_indicator', 'N/A')}")
                        st.write(f"**Sell Signal:** {strategy.get('sell_indicator', 'N/A')}")
                    
                    with col2:
                        st.write(f"**Initial Balance:** ${strategy.get('initial_balance', 0):,.2f}")
                        st.write(f"**Position Size:** {strategy.get('position_size', 0)}%")
                        st.write(f"**Created:** {strategy.get('created_at', 'N/A')}")
                    
                    col1, col2, col3 = st.columns(3)
                    with col1:
                        if st.button("📊 Test Strategy", key=f"test_{i}"):
                            self._test_strategy(strategy)
                    with col2:
                        if st.button("✏️ Edit", key=f"edit_{i}"):
                            self._edit_strategy(strategy)
                    with col3:
                        if st.button("🗑️ Delete", key=f"delete_{i}"):
                            self._delete_strategy(strategy.get('id'))
        else:
            st.info("No trading strategies created yet. Create your first strategy!")
    
    def _show_account_settings(self):
        """Show account settings"""
        st.subheader("⚙️ Account Settings")
        
        # Change password
        with st.expander("🔐 Change Password"):
            current_password = st.text_input("Current Password:", type="password")
            new_password = st.text_input("New Password:", type="password")
            confirm_password = st.text_input("Confirm New Password:", type="password")
            
            if st.button("🔐 Update Password"):
                if new_password == confirm_password and new_password:
                    self._change_password(current_password, new_password)
                else:
                    st.error("Passwords do not match or are empty")
        
        # Notification settings
        with st.expander("🔔 Notification Settings"):
            email_notifications = st.checkbox("Email Notifications", value=True)
            price_alerts = st.checkbox("Price Alerts", value=True)
            signal_notifications = st.checkbox("Trading Signal Notifications", value=True)
            
            if st.button("💾 Save Settings"):
                self._save_notification_settings(email_notifications, price_alerts, signal_notifications)
        
        # Data export
        with st.expander("📤 Export Data"):
            col1, col2 = st.columns(2)
            
            with col1:
                if st.button("📊 Export Stock List"):
                    self._export_stock_list()
            
            with col2:
                if st.button("🎯 Export Strategies"):
                    self._export_strategies()
        
        # Account deletion
        with st.expander("⚠️ Danger Zone"):
            st.warning("⚠️ These actions cannot be undone!")
            
            if st.button("🗑️ Delete Account", type="secondary"):
                st.error("Account deletion is not implemented in this demo version.")
    
    def _get_current_user_data(self) -> Optional[Dict[str, Any]]:
        """Get current user data from API"""
        try:
            # Since the new API doesn't use Bearer tokens, make the call without auth headers
            response = requests.get(
                f"{API_BASE_URL}/auth/me",
                timeout=10
            )
            
            if response.status_code == 200:
                return response.json()
            else:
                return None
                
        except Exception as e:
            st.error(f"Error fetching user data: {e}")
            return None
    
    def _get_user_stock_list(self) -> List[str]:
        """Get user's stock list from API"""
        try:
            # Get username from current user
            username = self.session_state.current_user.get('username', 'test')
            
            # Fetch fresh stock list data from API
            response = requests.get(
                f"{API_BASE_URL}/auth/user/{username}/stock-list",
                headers={"accept": "application/json"},
                timeout=10
            )
            
            if response.status_code == 200:
                data = response.json()
                stock_list = data.get('stock_list', [])
                print(f"📊 Fetched stock list from API: {stock_list}")
                return stock_list
            else:
                print(f"❌ API call failed with status {response.status_code}: {response.text}")
                # Fallback to cached data if API call fails
                user_data = self._get_current_user_data()
                fallback_list = user_data.get('stock_list', []) if user_data else []
                print(f"📊 Using fallback stock list: {fallback_list}")
                return fallback_list
                
        except Exception as e:
            print(f"❌ Error fetching stock list: {e}")
            # Fallback to cached data if API call fails
            user_data = self._get_current_user_data()
            fallback_list = user_data.get('stock_list', []) if user_data else []
            print(f"📊 Using fallback stock list: {fallback_list}")
            return fallback_list
    
    def _get_user_strategies(self) -> List[Dict[str, Any]]:
        """Get user's trading strategies"""
        user_data = self._get_current_user_data()
        return user_data.get('strategies', []) if user_data else []
    
    def _add_stock_to_list(self, symbol: str):
        """Add stock to user's watchlist"""
        try:
            # Since the new API doesn't use Bearer tokens, make the call without auth headers
            response = requests.post(
                f"{API_BASE_URL}/user/stocks/add",
                json={"symbol": symbol},
                timeout=10
            )
            
            if response.status_code == 200:
                st.success(f"✅ Added {symbol} to your watchlist")
                # Refresh user data to get updated stock list
                self._refresh_user_data()
                st.rerun()
            else:
                st.error(f"Failed to add {symbol}: {response.json().get('detail', 'Unknown error')}")
                
        except Exception as e:
            st.error(f"Error adding stock: {e}")
    
    def _remove_stock_from_list(self, symbol: str):
        """Remove stock from user's watchlist"""
        try:
            # Since the new API doesn't use Bearer tokens, make the call without auth headers
            response = requests.delete(
                f"{API_BASE_URL}/user/stocks/remove",
                json={"symbol": symbol},
                timeout=10
            )
            
            if response.status_code == 200:
                st.success(f"✅ Removed {symbol} from your watchlist")
                # Refresh user data to get updated stock list
                self._refresh_user_data()
                st.rerun()
            else:
                st.error(f"Failed to remove {symbol}: {response.json().get('detail', 'Unknown error')}")
                
        except Exception as e:
            st.error(f"Error removing stock: {e}")
    
    def _bulk_add_stocks(self, symbols: List[str]):
        """Bulk add stocks to watchlist"""
        try:
            # Since the new API doesn't use Bearer tokens, make the call without auth headers
            response = requests.post(
                f"{API_BASE_URL}/user/stocks/bulk-add",
                json={"symbols": symbols},
                timeout=10
            )
            
            if response.status_code == 200:
                st.success(f"✅ Added {len(symbols)} stocks to your watchlist")
                # Refresh user data to get updated stock list
                self._refresh_user_data()
                st.rerun()
            else:
                st.error(f"Failed to add stocks: {response.json().get('detail', 'Unknown error')}")
                
        except Exception as e:
            st.error(f"Error adding stocks: {e}")
    
    def _refresh_user_data(self) -> dict:
        """Refresh user data from API"""
        try:
            # Get username from current user
            username = self.session_state.current_user.get('username', 'test')
            
            # Fetch fresh user data from API using the specific user endpoint
            response = requests.get(
                f"{API_BASE_URL}/auth/user/{username}",
                headers={"accept": "application/json"},
                timeout=10
            )
            
            if response.status_code == 200:
                user_data = response.json()
                # Update session state with fresh data
                self.session_state.current_user = user_data
                return user_data
            else:
                return None
                
        except Exception as e:
            print(f"Error refreshing user data: {e}")
            return None
    
    def _save_strategy(self, name: str, description: str, buy_indicator: str, sell_indicator: str, initial_balance: float, position_size: int):
        """Save a new trading strategy"""
        try:
            # Since the new API doesn't use Bearer tokens, make the call without auth headers
            
            strategy_data = {
                "name": name,
                "description": description,
                "buy_indicator": buy_indicator,
                "sell_indicator": sell_indicator,
                "initial_balance": initial_balance,
                "position_size": position_size
            }
            
            response = requests.post(
                f"{API_BASE_URL}/user/strategies/create",
                json=strategy_data,
                timeout=10
            )
            
            if response.status_code == 200:
                st.success(f"✅ Strategy '{name}' saved successfully")
                st.rerun()
            else:
                st.error(f"Failed to save strategy: {response.json().get('detail', 'Unknown error')}")
                
        except Exception as e:
            st.error(f"Error saving strategy: {e}")
    
    def _test_strategy(self, strategy: Dict[str, Any]):
        """Test a trading strategy"""
        st.info(f"🧪 Testing strategy: {strategy.get('name', 'Unnamed')}")
        st.write("Strategy testing functionality would be implemented here.")
    
    def _edit_strategy(self, strategy: Dict[str, Any]):
        """Edit a trading strategy"""
        st.info(f"✏️ Editing strategy: {strategy.get('name', 'Unnamed')}")
        st.write("Strategy editing functionality would be implemented here.")
    
    def _delete_strategy(self, strategy_id: str):
        """Delete a trading strategy"""
        try:
            # Since the new API doesn't use Bearer tokens, make the call without auth headers
            response = requests.delete(
                f"{API_BASE_URL}/user/strategies/{strategy_id}",
                timeout=10
            )
            
            if response.status_code == 200:
                st.success("✅ Strategy deleted successfully")
                st.rerun()
            else:
                st.error(f"Failed to delete strategy: {response.json().get('detail', 'Unknown error')}")
                
        except Exception as e:
            st.error(f"Error deleting strategy: {e}")
    
    def _change_password(self, current_password: str, new_password: str):
        """Change user password"""
        try:
            # Since the new API doesn't use Bearer tokens, make the call without auth headers
            
            password_data = {
                "current_password": current_password,
                "new_password": new_password
            }
            
            response = requests.post(
                f"{API_BASE_URL}/user/change-password",
                json=password_data,
                timeout=10
            )
            
            if response.status_code == 200:
                st.success("✅ Password changed successfully")
            else:
                st.error(f"Failed to change password: {response.json().get('detail', 'Unknown error')}")
                
        except Exception as e:
            st.error(f"Error changing password: {e}")
    
    def _save_notification_settings(self, email_notifications: bool, price_alerts: bool, signal_notifications: bool):
        """Save notification settings"""
        try:
            # Since the new API doesn't use Bearer tokens, make the call without auth headers
            
            settings_data = {
                "email_notifications": email_notifications,
                "price_alerts": price_alerts,
                "signal_notifications": signal_notifications
            }
            
            response = requests.post(
                f"{API_BASE_URL}/user/settings/notifications",
                json=settings_data,
                timeout=10
            )
            
            if response.status_code == 200:
                st.success("✅ Notification settings saved")
            else:
                st.error(f"Failed to save settings: {response.json().get('detail', 'Unknown error')}")
                
        except Exception as e:
            st.error(f"Error saving settings: {e}")
    
    def _export_stock_list(self):
        """Export user's stock list"""
        stock_list = self._get_user_stock_list()
        if stock_list:
            df = pd.DataFrame({"Symbol": stock_list})
            st.download_button(
                label="📥 Download Stock List (CSV)",
                data=df.to_csv(index=False),
                file_name="stock_list.csv",
                mime="text/csv"
            )
        else:
            st.warning("No stocks to export")
    
    def _export_strategies(self):
        """Export user's trading strategies"""
        strategies = self._get_user_strategies()
        if strategies:
            df = pd.DataFrame(strategies)
            st.download_button(
                label="📥 Download Strategies (CSV)",
                data=df.to_csv(index=False),
                file_name="trading_strategies.csv",
                mime="text/csv"
            )
        else:
            st.warning("No strategies to export") 