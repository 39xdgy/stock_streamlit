"""
Paper Trading page for the Stock Analysis Dashboard
"""

import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import requests
from datetime import datetime
from typing import Dict, Any, Optional
from config import API_BASE_URL

class PaperTradingPage:
    """Paper Trading page functionality"""
    
    def __init__(self, session_state):
        self.session_state = session_state
    
    def show(self):
        """Show the paper trading page"""
        st.header("🎯 Paper Trading")
        
        # Trading configuration
        col1, col2 = st.columns([2, 1])
        with col1:
            symbol = st.text_input("Stock Symbol:", value="AAPL", placeholder="e.g., AAPL, TSLA, MSFT")
        with col2:
            if st.button("🚀 Simulate Trading", type="primary"):
                self.simulate_trading(symbol.upper())
        
        # Strategy configuration
        st.subheader("📊 Trading Strategy")
        col1, col2, col3 = st.columns(3)
        
        with col1:
            buy_indicator = st.selectbox("Buy Signal:", ["rsi", "macd", "kdj"], key="pt_buy")
            initial_balance = st.number_input("Initial Balance ($):", min_value=1000, value=10000, step=1000)
        
        with col2:
            sell_indicator = st.selectbox("Sell Signal:", ["rsi", "macd", "kdj"], key="pt_sell")
            period = st.selectbox("Trading Period:", ["1mo", "3mo", "6mo", "1y"], index=2)
        
        with col3:
            position_size = st.slider("Position Size (%):", min_value=10, max_value=100, value=50, step=10)
            stop_loss = st.number_input("Stop Loss (%):", min_value=1, max_value=20, value=10, step=1)
        
        # Advanced options
        with st.expander("⚙️ Advanced Options"):
            col1, col2 = st.columns(2)
            with col1:
                commission = st.number_input("Commission ($):", min_value=0.0, value=9.99, step=0.01)
                slippage = st.number_input("Slippage (%):", min_value=0.0, max_value=1.0, value=0.1, step=0.01)
            with col2:
                max_positions = st.number_input("Max Positions:", min_value=1, max_value=10, value=3, step=1)
                rebalance_freq = st.selectbox("Rebalance Frequency:", ["daily", "weekly", "monthly"])
        
        # Run simulation button
        if st.button("📈 Run Paper Trading Simulation", type="primary"):
            self.simulate_trading(
                symbol.upper(), period, buy_indicator, sell_indicator,
                initial_balance, position_size, stop_loss, commission,
                slippage, max_positions, rebalance_freq
            )
    
    def simulate_trading(self, symbol: str, period: str = "6mo", buy_indicator: str = "rsi",
                        sell_indicator: str = "rsi", initial_balance: float = 10000,
                        position_size: float = 50, stop_loss: float = 10,
                        commission: float = 9.99, slippage: float = 0.1,
                        max_positions: int = 3, rebalance_freq: str = "daily"):
        """Simulate paper trading"""
        if not symbol:
            st.error("Please enter a stock symbol")
            return
        
        st.subheader(f"🎯 Paper Trading Simulation: {symbol.upper()}")
        
        # Try to get data from backend API first
        api_result = self._get_api_simulation(symbol, period, buy_indicator, sell_indicator,
                                            initial_balance, position_size, stop_loss,
                                            commission, slippage, max_positions, rebalance_freq)
        
        if api_result and "error" not in api_result:
            # Use API result
            self._display_api_simulation(api_result)
        else:
            # Fallback to local simulation
            st.error("❌ Backend API not available. Please ensure the backend is running.")
            st.info("💡 The backend API provides more accurate paper trading simulation.")
    
    def _get_api_simulation(self, symbol: str, period: str, buy_indicator: str, sell_indicator: str,
                           initial_balance: float, position_size: float, stop_loss: float,
                           commission: float, slippage: float, max_positions: int, rebalance_freq: str) -> Optional[Dict[str, Any]]:
        """Get paper trading simulation from backend API"""
        try:
            # Since the new API doesn't use Bearer tokens, make the call without auth headers
            
            request_data = {
                "symbol": symbol,
                "period": period,
                "buy_indicator": buy_indicator,
                "sell_indicator": sell_indicator,
                "initial_balance": initial_balance,
                "position_size": position_size,
                "stop_loss": stop_loss,
                "commission": commission,
                "slippage": slippage,
                "max_positions": max_positions,
                "rebalance_frequency": rebalance_freq
            }
            
            response = requests.post(
                f"{API_BASE_URL}/paper_trading/{symbol}/simulate",
                json=request_data,
                timeout=60
            )
            
            if response.status_code == 200:
                return response.json()
            else:
                st.warning(f"API Error: {response.status_code} - Falling back to local simulation")
                return None
                
        except Exception as e:
            st.warning(f"API Connection Error: {e} - Falling back to local simulation")
            return None
    
    def _display_api_simulation(self, result: Dict[str, Any]):
        """Display API simulation results"""
        st.success("✅ Using backend API simulation")
        
        # Display summary metrics
        self._display_simulation_summary(result)
        
        # Display trade history
        if "trades" in result:
            self._display_trade_history(result["trades"])
        
        # Display performance chart
        if "performance_data" in result:
            self._display_performance_chart(result["performance_data"])
    
    # Removed _perform_local_simulation function - using backend API only
    
    # Removed all calculation and simulation functions - using backend API only
    
    def _display_simulation_summary(self, result: Dict[str, Any]):
        """Display simulation summary metrics"""
        st.subheader("📊 Simulation Summary")
        
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("Initial Balance", f"${result['initial_balance']:,.2f}")
        
        with col2:
            st.metric("Final Balance", f"${result['final_balance']:,.2f}")
        
        with col3:
            return_color = "green" if result['total_return'] > 0 else "red"
            st.metric("Total Return", f"{result['total_return']:.2f}%", 
                     delta=f"{result['total_return']:.2f}%")
        
        with col4:
            st.metric("Total Trades", result['total_trades'])
        
        # Comparison with buy and hold
        st.info(f"📈 Buy & Hold Return: {result['buy_hold_return']:.2f}%")
        
        if result['total_return'] > result['buy_hold_return']:
            st.success(f"🎉 Strategy outperformed buy & hold by {result['total_return'] - result['buy_hold_return']:.2f}%")
        else:
            st.warning(f"⚠️ Strategy underperformed buy & hold by {result['buy_hold_return'] - result['total_return']:.2f}%")
    
    def _display_trade_history(self, trades: list):
        """Display trade history"""
        if not trades:
            st.info("No trades were executed during the simulation period.")
            return
        
        st.subheader("📋 Trade History")
        
        # Convert to DataFrame for better display
        trades_df = pd.DataFrame(trades)
        trades_df['date'] = pd.to_datetime(trades_df['date'])
        trades_df = trades_df.sort_values('date')
        
        # Format the display
        display_df = trades_df.copy()
        display_df['price'] = display_df['price'].round(2)
        display_df['balance'] = display_df['balance'].round(2)
        
        st.dataframe(display_df, use_container_width=True)
        
        # Trade statistics
        buy_trades = len(trades_df[trades_df['action'] == 'BUY'])
        sell_trades = len(trades_df[trades_df['action'] == 'SELL'])
        
        col1, col2 = st.columns(2)
        with col1:
            st.metric("Buy Trades", buy_trades)
        with col2:
            st.metric("Sell Trades", sell_trades)
    
    def _display_performance_chart(self, performance_data: list):
        """Display performance chart"""
        st.subheader("📈 Performance Chart")
        
        # Convert to DataFrame
        perf_df = pd.DataFrame(performance_data)
        perf_df['date'] = pd.to_datetime(perf_df['date'])
        
        # Create chart
        fig = go.Figure()
        
        fig.add_trace(go.Scatter(
            x=perf_df['date'],
            y=perf_df['portfolio_value'],
            mode='lines',
            name='Portfolio Value',
            line=dict(color='blue')
        ))
        
        fig.add_trace(go.Scatter(
            x=perf_df['date'],
            y=perf_df['balance'],
            mode='lines',
            name='Cash Balance',
            line=dict(color='green')
        ))
        
        fig.update_layout(
            title="Portfolio Performance Over Time",
            xaxis_title="Date",
            yaxis_title="Value ($)",
            height=400
        )
        
        st.plotly_chart(fig, use_container_width=True) 