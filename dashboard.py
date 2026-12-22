"""
Dashboard page for the Stock Analysis Dashboard
"""

import streamlit as st
import plotly.graph_objects as go
from datetime import datetime
from config import API_BASE_URL
import requests

class DashboardPage:
    """Dashboard page functionality"""
    
    def __init__(self, session_state):
        self.session_state = session_state
    
    def show(self):
        """Show the dashboard page"""
        # Check if we should show quick analysis
        if self.session_state.show_quick_analysis and self.session_state.quick_analysis_symbol:
            self._show_quick_analysis_page()
            return
        
        self._show_main_dashboard()
    
    def _show_main_dashboard(self):
        """Show main dashboard with overview and quick actions"""
        st.header("🏠 Dashboard")
        
        # API Connection Status
        api_status = self._check_api_connection()
        if api_status:
            st.success("✅ Connected to Stock API")
        else:
            st.warning("⚠️ Stock API not available - running in local mode")
        
        # Quick stock lookup
        col1, col2 = st.columns([2, 1])
        with col1:
            stock_symbol = st.text_input("Enter Stock Symbol:", value="AAPL", placeholder="e.g., AAPL, TSLA, MSFT")
        
        with col2:
            if st.button("🔍 Quick Analysis", type="primary"):
                self.session_state.show_quick_analysis = True
                self.session_state.quick_analysis_symbol = stock_symbol
                st.rerun()
        
        # Market overview
        self._show_market_overview()
        
        # Recent activity and news
        self._show_recent_activity()
    
    def _show_quick_analysis_page(self):
        """Show the quick analysis page"""
        symbol = self.session_state.quick_analysis_symbol
        
        # Back button
        if st.button("← Back to Dashboard"):
            self.session_state.show_quick_analysis = False
            self.session_state.quick_analysis_symbol = None
            st.rerun()
        
        # Show the analysis
        self._quick_stock_analysis(symbol)
        
        # Back button at the bottom too
        if st.button("← Back to Dashboard", key="back_bottom"):
            self.session_state.show_quick_analysis = False
            self.session_state.quick_analysis_symbol = None
            st.rerun()
    
    def _show_market_overview(self):
        """Show market overview section"""
        st.subheader("📊 Market Overview")
        
        # Get user's stock list for market overview
        user_stocks = []
        if self.session_state.current_user:
            # Try to refresh user data from API to get latest stock list
            try:
                updated_user = self._refresh_user_data()
                if updated_user and 'stock_list' in updated_user:
                    user_stocks = updated_user.get('stock_list', [])
                else:
                    user_stocks = self.session_state.current_user.get('stock_list', [])
            except Exception as e:
                st.warning(f"Could not refresh user data: {e}")
                user_stocks = self.session_state.current_user.get('stock_list', [])
        
        # User stocks info
        if user_stocks:
            st.info(f"📊 Found {len(user_stocks)} stocks in your watchlist")
        
        if user_stocks and len(user_stocks) > 0:
            # Display user's stocks
            st.write(f"**Your Watchlist ({len(user_stocks)} stocks):**")
            
            # Create columns based on number of stocks (max 4 columns)
            num_stocks = len(user_stocks)
            if num_stocks <= 4:
                cols = st.columns(num_stocks)
                for i, stock in enumerate(user_stocks):
                    with cols[i]:
                        self._display_stock_card(stock)
            else:
                # For more than 4 stocks, show in rows of 4
                for i in range(0, num_stocks, 4):
                    row_stocks = user_stocks[i:i+4]
                    cols = st.columns(len(row_stocks))
                    for j, stock in enumerate(row_stocks):
                        with cols[j]:
                            self._display_stock_card(stock)
        else:
            # Fallback to popular stocks if user has no stocks
            st.write("**Popular Stocks:**")
            col1, col2, col3, col4 = st.columns(4)
            popular_stocks = ["AAPL", "TSLA", "MSFT", "GOOGL"]
            
            for i, stock in enumerate(popular_stocks):
                with [col1, col2, col3, col4][i]:
                    self._display_stock_card(stock)
    
    def _show_recent_activity(self):
        """Show recent activity section"""
        st.subheader("📰 Recent Activity")
        col1, col2 = st.columns([2, 1])
        
        with col1:
            st.info("💡 **Quick Tips:**")
            st.write("• Use Technical Analysis to view indicators like RSI, MACD, and KDJ")
            st.write("• Try Paper Trading to simulate trading strategies")
            st.write("• Use Market Scanner to find the best performing stocks")
            st.write("• Check Trading Signals for real-time buy/sell recommendations")
        
        with col2:
            st.success("🚀 **Getting Started:**")
            st.write("1. Enter a stock symbol above")
            st.write("2. Navigate to Technical Analysis")
            st.write("3. Explore different indicators")
            st.write("4. Try paper trading simulation")
    
    def _quick_stock_analysis(self, symbol: str):
        """Perform quick analysis of a stock"""
        try:
            # Header for the analysis
            st.header(f"🔍 Quick Analysis: {symbol.upper()}")
            
            # Get stock data from backend API - no authentication required
            try:
                response = requests.get(
                    f"{API_BASE_URL}/stocks/{symbol}/info",
                    headers={"accept": "application/json"},
                    timeout=10
                )
            except Exception as e:
                st.error(f"❌ Error connecting to API: {e}")
                return
            
            if response.status_code != 200:
                st.error(f"❌ Backend API not available. Please ensure the backend is running.")
                st.info("💡 The backend API provides comprehensive stock analysis.")
                st.info("💡 You can test the API manually with:")
                st.code(f"""
curl -X 'GET' 'http://localhost:8000/api/v1/stocks/{symbol}/info' \\
  -H 'accept: application/json'
                """)
                return
            
            stock_data = response.json()
            info = stock_data.get('info', {})
            hist_data = stock_data.get('history', [])
            
            if not hist_data:
                st.error(f"No data found for {symbol}")
                return
            
            # Display basic info in a more prominent way
            st.subheader("📊 Key Metrics")
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                current_price = hist_data[-1].get('close', 0)
                st.metric("Current Price", f"${current_price:.2f}")
            
            with col2:
                prev_price = hist_data[-2].get('close', current_price) if len(hist_data) > 1 else current_price
                change = current_price - prev_price
                change_pct = (change / prev_price) * 100 if prev_price > 0 else 0
                st.metric("Daily Change", f"${change:.2f}", f"{change_pct:.2f}%")
            
            with col3:
                volume = hist_data[-1].get('volume', 0)
                st.metric("Volume", f"{volume:,}")
            
            with col4:
                market_cap = info.get('marketCap', 0)
                if market_cap:
                    market_cap_b = market_cap / 1e9
                    st.metric("Market Cap", f"${market_cap_b:.1f}B")
                else:
                    st.metric("Market Cap", "N/A")
            
            # Additional metrics
            st.subheader("📈 Performance Metrics")
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                # 1-week change
                if len(hist_data) >= 5:
                    week_change = current_price - hist_data[-5].get('close', current_price)
                    week_change_pct = (week_change / hist_data[-5].get('close', current_price)) * 100
                else:
                    week_change = 0
                    week_change_pct = 0
                st.metric("1-Week Change", f"${week_change:.2f}", f"{week_change_pct:.2f}%")
            
            with col2:
                # 1-month change
                month_change = current_price - hist_data[0].get('close', current_price)
                month_change_pct = (month_change / hist_data[0].get('close', current_price)) * 100 if hist_data[0].get('close', 0) > 0 else 0
                st.metric("1-Month Change", f"${month_change:.2f}", f"{month_change_pct:.2f}%")
            
            with col3:
                # High and Low
                highs = [d.get('high', 0) for d in hist_data]
                lows = [d.get('low', 0) for d in hist_data]
                high = max(highs) if highs else 0
                low = min(lows) if lows else 0
                st.metric("Range (High-Low)", f"${high:.2f} - ${low:.2f}")
            
            with col4:
                # Average volume
                volumes = [d.get('volume', 0) for d in hist_data]
                avg_volume = sum(volumes) / len(volumes) if volumes else 0
                st.metric("Avg Volume", f"{avg_volume:,.0f}")
            
            # Price chart with more details
            st.subheader("📊 Price Chart")
            fig = go.Figure()
            
            # Prepare data for chart
            dates = [d.get('date', '') for d in hist_data]
            opens = [d.get('open', 0) for d in hist_data]
            highs = [d.get('high', 0) for d in hist_data]
            lows = [d.get('low', 0) for d in hist_data]
            closes = [d.get('close', 0) for d in hist_data]
            
            # Add candlestick chart
            fig.add_trace(go.Candlestick(
                x=dates,
                open=opens,
                high=highs,
                low=lows,
                close=closes,
                name='OHLC'
            ))
            
            fig.update_layout(
                title=f"{symbol.upper()} Price Chart (1 Month)",
                xaxis_title="Date",
                yaxis_title="Price ($)",
                height=500,
                showlegend=False
            )
            
            st.plotly_chart(fig, use_container_width=True)
            
            # Stock information
            if info:
                st.subheader("ℹ️ Company Information")
                col1, col2 = st.columns(2)
                
                with col1:
                    if 'longName' in info and info['longName']:
                        st.write(f"**Company:** {info['longName']}")
                    if 'sector' in info and info['sector']:
                        st.write(f"**Sector:** {info['sector']}")
                    if 'industry' in info and info['industry']:
                        st.write(f"**Industry:** {info['industry']}")
                
                with col2:
                    if 'trailingPE' in info and info['trailingPE']:
                        st.write(f"**P/E Ratio:** {info['trailingPE']:.2f}")
                    if 'dividendYield' in info and info['dividendYield']:
                        st.write(f"**Dividend Yield:** {info['dividendYield']*100:.2f}%")
                    if 'fiftyTwoWeekHigh' in info and info['fiftyTwoWeekHigh']:
                        st.write(f"**52-Week High:** ${info['fiftyTwoWeekHigh']:.2f}")
            
            # Analysis complete
            
        except Exception as e:
            st.error(f"Error analyzing {symbol}: {str(e)}")
    
    def _display_stock_card(self, symbol: str):
        """Display a stock card with basic info"""
        try:
            # Get stock data from backend API - no authentication required
            response = requests.get(
                f"{API_BASE_URL}/stocks/{symbol}/price",
                headers={"accept": "application/json"},
                timeout=10
            )
            
            if response.status_code != 200:
                # Show a simple card with just the symbol
                st.markdown(f"""
                <div class="metric-card info-metric">
                    <h4>{symbol}</h4>
                    <h3>N/A</h3>
                    <p>API Unavailable</p>
                </div>
                """, unsafe_allow_html=True)
                return
            
            stock_data = response.json()
            current_price = stock_data.get('current_price', 0)
            prev_price = stock_data.get('previous_price', current_price)
            change = stock_data.get('change', current_price - prev_price)
            change_pct = stock_data.get('change_percent', (change / prev_price) * 100 if prev_price > 0 else 0)
            
            # Determine color based on performance
            if change > 0:
                color = "success"
                arrow = "↗️"
            elif change < 0:
                color = "error"
                arrow = "↘️"
            else:
                color = "info"
                arrow = "→"
            
            st.markdown(f"""
            <div class="metric-card {color}-metric">
                <h4>{symbol} {arrow}</h4>
                <h3>${current_price:.2f}</h3>
                <p>{change:+.2f} ({change_pct:+.2f}%)</p>
            </div>
            """, unsafe_allow_html=True)
            
        except Exception as e:
            # Show a simple card with just the symbol
            st.markdown(f"""
            <div class="metric-card info-metric">
                <h4>{symbol}</h4>
                <h3>N/A</h3>
                <p>Error Loading</p>
            </div>
            """, unsafe_allow_html=True)
    
    def _check_api_connection(self) -> bool:
        """Check if the API is available"""
        try:
            response = requests.get(f"{API_BASE_URL.replace('/api/v1', '')}/", timeout=5)
            return response.status_code == 200
        except:
            return False
    
    def _refresh_user_data(self) -> dict:
        """Refresh user data from API"""
        try:
            # Since the new API doesn't use Bearer tokens, make the call without auth headers
            response = requests.get(
                f"{API_BASE_URL}/auth/me",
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