"""
Trading Signals page for the Stock Analysis Dashboard
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import requests
from typing import Dict, Any, List, Optional
from config import API_BASE_URL

class TradingSignalsPage:
    """Trading Signals page functionality"""
    
    def __init__(self, session_state):
        self.session_state = session_state
    
    def show(self):
        """Show the trading signals page"""
        st.header("📊 Trading Signals")
        
        # Signal configuration
        col1, col2 = st.columns(2)
        
        with col1:
            # Single stock input
            single_symbol = st.text_input("Single Stock Symbol:", value="AAPL", placeholder="e.g., AAPL, TSLA, MSFT")
            
            # Multiple stocks input
            st.write("**Or enter multiple stocks:**")
            multiple_symbols = st.text_area(
                "Stock Symbols (one per line):",
                placeholder="AAPL\nTSLA\nMSFT\nGOOGL\nAMZN",
                help="Enter multiple stock symbols, one per line"
            )
            
            # Choose input method
            use_multiple = st.checkbox("Use multiple stocks", help="Check this to analyze multiple stocks at once")
            
            period = st.selectbox("Period:", ["1mo", "3mo", "6mo", "1y", "2y"], index=3)
            signal_type = st.selectbox("Signal Type:", ["rsi", "macd", "kdj"], index=2)
        
        with col2:
            buy_threshold = st.number_input("Buy Threshold:", min_value=0, max_value=100, value=20)
            sell_threshold = st.number_input("Sell Threshold:", min_value=0, max_value=100, value=80)
        
        # Advanced options
        with st.expander("Advanced Options"):
            col1, col2, col3 = st.columns(3)
            with col1:
                rsi_oversold = st.number_input("RSI Oversold:", min_value=0, max_value=50, value=30)
                rsi_overbought = st.number_input("RSI Overbought:", min_value=50, max_value=100, value=70)
            with col2:
                macd_sensitivity = st.slider("MACD Sensitivity:", min_value=0.1, max_value=2.0, value=1.0, step=0.1)
                kdj_sensitivity = st.number_input("KDJ Sensitivity:", min_value=1, max_value=20, value=5)
            with col3:
                volume_threshold = st.number_input("Volume Threshold:", min_value=1000, value=10000, step=1000)
                price_change_threshold = st.number_input("Price Change Threshold:", min_value=1, value=5)
        
        if st.button("🔍 Generate Trading Signals", type="primary"):
            # Prepare stock list
            if use_multiple and multiple_symbols.strip():
                # Parse multiple stocks
                stocks = [s.strip().upper() for s in multiple_symbols.split('\n') if s.strip()]
                if not stocks:
                    st.error("Please enter at least one stock symbol.")
                    return
            else:
                # Use single stock
                if not single_symbol.strip():
                    st.error("Please enter a stock symbol.")
                    return
                stocks = [single_symbol.strip().upper()]
            
            self.generate_signals(
                stocks, period, signal_type, buy_threshold, sell_threshold,
                rsi_oversold, rsi_overbought, macd_sensitivity, kdj_sensitivity, 
                volume_threshold, price_change_threshold
            )
    
    def generate_signals(self, stocks: List[str], period: str, signal_type: str, buy_threshold: int, sell_threshold: int,
                        rsi_oversold: int, rsi_overbought: int, macd_sensitivity: float, kdj_sensitivity: int, 
                        volume_threshold: int, price_change_threshold: int):
        """Generate trading signals"""
        if len(stocks) == 1:
            st.info(f"🔍 Generating trading signals for {stocks[0]}...")
        else:
            st.info(f"🔍 Generating trading signals for {len(stocks)} stocks: {', '.join(stocks)}...")
        
        # Try to get signals from API first
        api_signals = self._get_api_signals(stocks, period, signal_type, buy_threshold, sell_threshold,
                                          rsi_oversold, rsi_overbought, macd_sensitivity, kdj_sensitivity, 
                                          volume_threshold, price_change_threshold, 1, 0.5)
        
        if api_signals:
            self._display_api_signals(api_signals)
        else:
            # Fallback to local signal generation
            st.error("❌ Backend API not available. Please ensure the backend is running.")
            st.info("💡 The backend API provides more accurate trading signals.")
    
    def _get_api_signals(self, stocks: List[str], period: str, signal_type: str, buy_threshold: int, sell_threshold: int,
                        rsi_oversold: int, rsi_overbought: int, macd_sensitivity: float, kdj_sensitivity: int, 
                        volume_threshold: int, price_change_threshold: int, confirmation_periods: int, 
                        signal_strength_threshold: float) -> Optional[Dict[str, Any]]:
        """Get trading signals from backend API"""
        try:
            # Prepare request data according to the API specification
            request_data = {
                "stocks": stocks,  # Now supports multiple stocks
                "buy_indicator": "kdj",  # Using KDJ as specified in the curl example
                "sell_indicator": "kdj",  # Using KDJ as specified in the curl example
                "buy_threshold": buy_threshold,
                "sell_threshold": sell_threshold,
                "period": period
            }
            
            headers = {
                "accept": "application/json",
                "Content-Type": "application/json"
            }
            
            # Debug: Show what we're sending
            st.info(f"📤 Sending request for {len(stocks)} stocks: {stocks}")
            
            response = requests.post(
                f"{API_BASE_URL}/trading_signals/current",
                json=request_data,
                headers=headers,
                timeout=30
            )
            
            if response.status_code == 200:
                return response.json()
            else:
                st.warning(f"API Error: {response.status_code} - {response.text}")
                return None
                
        except Exception as e:
            st.warning(f"API Connection Error: {e} - Falling back to local signal generation")
            return None
    
    def _display_api_signals(self, signals: Dict[str, Any]):
        """Display API trading signals"""
        st.success("✅ Using backend API signals")
        
        # Display signal summary
        self._display_signal_summary(signals)
        
        # Display individual signals
        if "signals" in signals:
            self._display_individual_signals(signals["signals"])
        
        # Display signal chart
        if "signals" in signals:
            self._display_signal_chart(signals["signals"])
    
    def _display_signal_summary(self, result: Dict[str, Any]):
        """Display signal summary"""
        st.subheader("📊 Signal Summary")
        
        summary = result.get("summary", {})
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("Total Stocks", summary.get("total_stocks", 0))
        
        with col2:
            st.metric("Buy Signals", summary.get("buy_signals", 0), delta=summary.get("buy_signals", 0))
        
        with col3:
            st.metric("Sell Signals", summary.get("sell_signals", 0), delta=-summary.get("sell_signals", 0))
        
        with col4:
            st.metric("Hold Signals", summary.get("hold_signals", 0))
        
        # Signal distribution
        if summary.get("total_stocks", 0) > 0:
            signal_dist = {
                'Buy': summary.get("buy_signals", 0),
                'Sell': summary.get("sell_signals", 0),
                'Hold': summary.get("hold_signals", 0)
            }
            
            fig = px.pie(
                values=list(signal_dist.values()),
                names=list(signal_dist.keys()),
                title="Signal Distribution",
                color_discrete_map={'Buy': 'green', 'Sell': 'red', 'Hold': 'gray'}
            )
            st.plotly_chart(fig, use_container_width=True)
    
    def _display_individual_signals(self, signals: List[Dict[str, Any]]):
        """Display individual signals"""
        if not signals:
            st.info("No signals generated for the specified criteria.")
            return
        
        st.subheader("📋 Individual Signals")
        
        # Create a summary table
        signal_data = []
        for signal in signals:
            # Safe price formatting
            current_price = signal.get('current_price')
            if current_price is not None:
                try:
                    price_str = f"${float(current_price):.2f}"
                except (ValueError, TypeError):
                    price_str = "N/A"
            else:
                price_str = "N/A"
            
            signal_data.append({
                'Stock': signal.get('stock', 'Unknown'),
                'Signal': signal.get('signal', 'Unknown'),
                'Current Price': price_str,
                'Last Updated': signal.get('last_updated', 'Unknown')
            })
        
        # Display summary table
        if signal_data:
            df = pd.DataFrame(signal_data)
            st.dataframe(df, use_container_width=True)
        
        # Detailed view for each signal
        for signal in signals:
            with st.expander(f"📊 {signal.get('stock', 'Unknown')} - {signal.get('signal', 'Unknown')}"):
                col1, col2 = st.columns(2)
                
                with col1:
                    st.write(f"**Signal:** {signal.get('signal', 'Unknown')}")
                    
                    # Safe price display
                    current_price = signal.get('current_price')
                    if current_price is not None:
                        try:
                            price_str = f"${float(current_price):.2f}"
                        except (ValueError, TypeError):
                            price_str = "N/A"
                    else:
                        price_str = "N/A"
                    st.write(f"**Current Price:** {price_str}")
                    st.write(f"**Last Updated:** {signal.get('last_updated', 'Unknown')}")
                
                with col2:
                    indicators = signal.get('indicators', {})
                    for key, value in indicators.items():
                        st.write(f"**{key.replace('_', ' ').title()}:** {value}")
                
                st.write(f"**Reasoning:** {signal.get('reasoning', 'No reasoning provided')}")
    
    def _display_signal_chart(self, signals: List[Dict[str, Any]]):
        """Display signal chart"""
        if not signals:
            return
        
        st.subheader("📈 Signal Visualization")
        
        # Create a simple chart showing signal distribution
        signal_counts = {}
        for signal in signals:
            signal_type = signal.get('signal', 'Unknown')
            signal_counts[signal_type] = signal_counts.get(signal_type, 0) + 1
        
        if signal_counts:
            fig = px.bar(
                x=list(signal_counts.keys()),
                y=list(signal_counts.values()),
                title="Signal Distribution",
                color=list(signal_counts.keys()),
                color_discrete_map={'BUY': 'green', 'SELL': 'red', 'HOLD': 'gray'}
            )
            fig.update_layout(height=400)
            st.plotly_chart(fig, use_container_width=True)
            
            # Additional chart: Stock performance by signal type
            if len(signals) > 1:
                stock_signals = []
                for signal in signals:
                    # Safe price handling for chart
                    current_price = signal.get('current_price')
                    if current_price is not None:
                        try:
                            price_value = float(current_price)
                        except (ValueError, TypeError):
                            price_value = 0
                    else:
                        price_value = 0
                    
                    stock_signals.append({
                        'Stock': signal.get('stock', 'Unknown'),
                        'Signal': signal.get('signal', 'Unknown'),
                        'Price': price_value
                    })
                
                df = pd.DataFrame(stock_signals)
                fig2 = px.bar(
                    df,
                    x='Stock',
                    y='Price',
                    color='Signal',
                    title="Stock Prices by Signal Type",
                    color_discrete_map={'BUY': 'green', 'SELL': 'red', 'HOLD': 'gray'}
                )
                fig2.update_layout(height=400, xaxis_tickangle=-45)
                st.plotly_chart(fig2, use_container_width=True)
