"""
Technical Analysis page for the Stock Analysis Dashboard
"""

import streamlit as st
import plotly.graph_objects as go
import plotly.express as px
import requests
from datetime import datetime
from typing import Dict, Any, Optional
from config import API_BASE_URL

class TechnicalAnalysisPage:
    """Technical Analysis page functionality"""
    
    def __init__(self, session_state):
        self.session_state = session_state
    
    def show(self):
        """Show the technical analysis page"""
        st.header("📈 Technical Analysis")
        
        # Stock symbol input
        symbol = st.text_input("Enter Stock Symbol:", value="AAPL", placeholder="e.g., AAPL, TSLA, MSFT")
        
        # Period and interval selection
        col1, col2 = st.columns(2)
        with col1:
            period = st.selectbox("Time Period:", ["1mo", "3mo", "6mo", "1y", "2y"], index=2)
        with col2:
            interval = st.selectbox("Interval:", ["1d", "1wk", "1mo"], index=0)
        
        # Indicator selection
        st.subheader("📊 Select Indicators")
        col1, col2, col3 = st.columns(3)
        with col1:
            show_kdj = st.checkbox("📈 KDJ", value=True)
        with col2:
            show_macd = st.checkbox("📊 MACD", value=True)
        with col3:
            show_rsi = st.checkbox("📉 RSI", value=True)
        
        # Analyze button
        if st.button("🚀 Perform Technical Analysis", type="primary"):
            if symbol and symbol.strip():
                self.analyze_stock(symbol.upper(), period, interval, show_kdj, show_macd, show_rsi)
            else:
                st.error("Please enter a stock symbol to analyze.")
    
    def analyze_stock(self, symbol: str, period: str = "6mo", interval: str = "1d", 
                     show_kdj: bool = True, show_macd: bool = True, show_rsi: bool = True):
        """Perform technical analysis on a stock"""
        if not symbol:
            st.error("Please enter a stock symbol")
            return
        
        st.subheader(f"📊 Technical Analysis: {symbol.upper()}")
        
        # Show analysis status
        with st.spinner(f"Analyzing {symbol.upper()}..."):
            # Get data from backend API
            api_data = self._get_api_data(symbol, period, interval)
            
            if api_data:
                # Display the raw API response for debugging
                with st.expander("🔍 Raw API Response"):
                    st.json(api_data)
                
                # Check if API data has the expected structure
                if "indicators" in api_data:
                    st.success("✅ Successfully retrieved technical analysis from backend API")
                    self._display_api_analysis(api_data, show_kdj, show_macd, show_rsi)
                else:
                    st.warning("⚠️ API data doesn't contain expected indicators structure")
                    st.info("💡 Expected structure: {'indicators': {'kdj': {...}, 'macd': {...}, 'rsi': {...}}}")
            else:
                st.error("❌ Failed to retrieve data from backend API.")
                st.info("💡 Please ensure the backend server is running on http://localhost:8000")
                st.info("💡 You can test the API manually with:")
                st.code(f"""
curl -X 'GET' 'http://localhost:8000/api/v1/technical_analysis/today/{symbol}?period={period}' \\
  -H 'accept: application/json'
                """)
    
    def _get_api_data(self, symbol: str, period: str, interval: str) -> Optional[Dict[str, Any]]:
        """Get technical analysis data from backend API"""
        try:
            # Use the new today endpoint
            response = requests.get(
                f"{API_BASE_URL}/technical_analysis/today/{symbol}",
                params={"period": period},
                headers={"accept": "application/json"},
                timeout=30
            )
            
            if response.status_code == 200:
                return response.json()
            else:
                st.warning(f"API Error: {response.status_code} - {response.text}")
                return None
                
        except Exception as e:
            st.warning(f"API Connection Error: {str(e)}")
            return None
    
    def _display_api_analysis(self, data: Dict[str, Any], show_kdj: bool, show_macd: bool, show_rsi: bool):
        """Display analysis results from API"""
        # Display basic information
        if "symbol" in data:
            st.subheader(f"📊 Technical Analysis: {data['symbol'].upper()}")
        
        if "date" in data:
            st.caption(f"📅 Analysis Date: {data['date']}")
        
        # Display current price information
        if "current_price" in data:
            price_data = data["current_price"]
            col1, col2, col3, col4, col5 = st.columns(5)
            with col1:
                st.metric("Close", f"${price_data['close']:.2f}")
            with col2:
                st.metric("Open", f"${price_data['open']:.2f}")
            with col3:
                st.metric("High", f"${price_data['high']:.2f}")
            with col4:
                st.metric("Low", f"${price_data['low']:.2f}")
            with col5:
                st.metric("Volume", f"{price_data['volume']:,}")
        
        # Display overall sentiment
        if "summary" in data:
            summary = data["summary"]
            overall_sentiment = summary.get("overall_sentiment", "neutral").lower()
            if "buy" in overall_sentiment:
                st.success(f"🎯 Overall Sentiment: BUY")
            elif "sell" in overall_sentiment:
                st.error(f"🎯 Overall Sentiment: SELL")
            else:
                st.warning(f"🎯 Overall Sentiment: NEUTRAL")
        
        # Display trading signals summary
        st.subheader("🎯 Trading Signals Summary")
        col1, col2, col3 = st.columns(3)
        
        with col1:
            if "indicators" in data and "kdj" in data["indicators"]:
                kdj_data = data["indicators"]["kdj"]
                if "signal" in kdj_data:
                    signal = kdj_data["signal"].lower()
                    if "buy" in signal:
                        st.success("📈 KDJ: Buy signal")
                    elif "sell" in signal:
                        st.error("📉 KDJ: Sell signal")
                    else:
                        st.warning("⏸️ KDJ: Hold")
                else:
                    st.info("📈 KDJ: Signal not available")
            else:
                st.info("📈 KDJ: Not available")
        
        with col2:
            if "indicators" in data and "macd" in data["indicators"]:
                macd_data = data["indicators"]["macd"]
                if "signal_text" in macd_data:
                    signal = macd_data["signal_text"].lower()
                    if "bullish" in signal:
                        st.success("📊 MACD: Buy signal")
                    elif "bearish" in signal:
                        st.warning("📊 MACD: Hold")
                    else:
                        st.warning("📊 MACD: Hold")
                else:
                    st.info("📊 MACD: Signal not available")
            else:
                st.info("📊 MACD: Not available")
        
        with col3:
            if "indicators" in data and "rsi" in data["indicators"]:
                rsi_data = data["indicators"]["rsi"]
                if "signal" in rsi_data:
                    signal = rsi_data["signal"].lower()
                    if "bullish" in signal:
                        st.success("📉 RSI: Buy signal")
                    elif "bearish" in signal:
                        st.warning("📉 RSI: Hold")
                    else:
                        st.warning("📉 RSI: Hold")
                else:
                    st.info("📉 RSI: Signal not available")
            else:
                st.info("📉 RSI: Not available")
        
        # Display individual indicator details
        st.subheader("📊 Detailed Indicator Analysis")
        
        # Debug: Show what indicators are available
        if "indicators" in data:
            available_indicators = list(data["indicators"].keys())
            st.success(f"✅ Available indicators: {', '.join(available_indicators)}")
        
        # Always display all indicators if available (regardless of checkbox settings)
        if "indicators" in data:
            if "kdj" in data["indicators"]:
                st.info("📈 Displaying KDJ analysis...")
                self._display_kdj_detailed(data["indicators"]["kdj"])
            
            if "macd" in data["indicators"]:
                st.info("📊 Displaying MACD analysis...")
                self._display_macd_detailed(data["indicators"]["macd"])
            
            if "rsi" in data["indicators"]:
                st.info("📉 Displaying RSI analysis...")
                self._display_rsi_detailed(data["indicators"]["rsi"])
        else:
            st.warning("⚠️ No indicators data available from API")
    
    # Removed _perform_local_analysis function - using backend API only
    
    # Removed all calculation functions - using backend API only
    
    def _display_kdj_detailed(self, kdj_data: Dict[str, Any]):
        """Display detailed KDJ analysis"""
        st.subheader("📈 KDJ Analysis")
        
        # Display K, D, J values
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            k_value = kdj_data.get("k", 0)
            st.metric("K Value", f"{k_value:.2f}")
        with col2:
            d_value = kdj_data.get("d", 0)
            st.metric("D Value", f"{d_value:.2f}")
        with col3:
            j_value = kdj_data.get("j", 0)
            st.metric("J Value", f"{j_value:.2f}")
        with col4:
            signal = kdj_data.get("signal", "Hold").lower()
            if "buy" in signal:
                display_signal = "Buy signal"
                signal_color = "green"
            elif "sell" in signal:
                display_signal = "Sell signal"
                signal_color = "red"
            else:
                display_signal = "Hold"
                signal_color = "orange"
            st.markdown(f"<div style='color: {signal_color}; font-weight: bold;'>{display_signal}</div>", unsafe_allow_html=True)
        
        # Display KDJ interpretation
        st.subheader("📊 KDJ Interpretation")
        if j_value > 80:
            st.warning(f"⚠️ Overbought condition - J value at {j_value:.1f} (above 80)")
        elif j_value < 20:
            st.success(f"✅ Oversold condition - J value at {j_value:.1f} (below 20)")
        elif k_value > d_value:
            st.info(f"📈 Bullish momentum - K value ({k_value:.1f}) above D value ({d_value:.1f})")
        else:
            st.warning(f"📉 Bearish momentum - K value ({k_value:.1f}) below D value ({d_value:.1f})")
    
    def _display_macd_detailed(self, macd_data: Dict[str, Any]):
        """Display detailed MACD analysis"""
        st.subheader("📊 MACD Analysis")
        
        # Display MACD values
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            macd_line = macd_data.get("macd", 0)
            st.metric("MACD Line", f"{macd_line:.4f}")
        with col2:
            signal_line = macd_data.get("signal", 0)
            st.metric("Signal Line", f"{signal_line:.4f}")
        with col3:
            histogram = macd_data.get("histogram", 0)
            st.metric("Histogram", f"{histogram:.4f}")
        with col4:
            signal = macd_data.get("signal_text", "Hold").lower()
            if "bullish" in signal:
                display_signal = "Buy signal"
                signal_color = "green"
            elif "bearish" in signal:
                display_signal = "Hold"
                signal_color = "orange"
            else:
                display_signal = "Hold"
                signal_color = "orange"
            st.markdown(f"<div style='color: {signal_color}; font-weight: bold;'>{display_signal}</div>", unsafe_allow_html=True)
        
        # Display MACD interpretation
        st.subheader("📊 MACD Interpretation")
        if macd_line > signal_line:
            st.success(f"✅ Bullish - MACD line ({macd_line:.4f}) above signal line ({signal_line:.4f})")
        elif macd_line < signal_line:
            st.error(f"📉 Bearish - MACD line ({macd_line:.4f}) below signal line ({signal_line:.4f})")
        else:
            st.info(f"📈 Neutral - MACD line equals signal line")
        
        # Display histogram analysis
        if histogram > 0:
            st.success(f"📈 Positive histogram: {histogram:.4f} (bullish momentum)")
        else:
            st.error(f"📉 Negative histogram: {histogram:.4f} (bearish momentum)")
    
    def _display_rsi_detailed(self, rsi_data: Dict[str, Any]):
        """Display detailed RSI analysis"""
        st.subheader("📉 RSI Analysis")
        
        # Display RSI values
        col1, col2, col3 = st.columns(3)
        with col1:
            rsi_value = rsi_data.get("rsi", 0)
            st.metric("RSI Value", f"{rsi_value:.2f}")
        with col2:
            period = rsi_data.get("period", 14)
            st.metric("RSI Period", f"{period}")
        with col3:
            signal = rsi_data.get("signal", "Hold").lower()
            if "bullish" in signal:
                display_signal = "Buy signal"
                signal_color = "green"
            elif "bearish" in signal:
                display_signal = "Hold"
                signal_color = "orange"
            else:
                display_signal = "Hold"
                signal_color = "orange"
            st.markdown(f"<div style='color: {signal_color}; font-weight: bold;'>{display_signal}</div>", unsafe_allow_html=True)
        
        # Display RSI interpretation
        st.subheader("📊 RSI Interpretation")
        if rsi_value <= 30:
            st.success(f"✅ Oversold condition - RSI at {rsi_value:.1f} (potential buy)")
        elif rsi_value >= 70:
            st.error(f"⚠️ Overbought condition - RSI at {rsi_value:.1f} (potential sell)")
        elif rsi_value > 50:
            st.info(f"📈 Bullish momentum - RSI at {rsi_value:.1f} (above 50)")
        else:
            st.warning(f"📉 Bearish momentum - RSI at {rsi_value:.1f} (below 50)")
        
        # Display threshold information
        st.info("📊 Oversold: ≤30, Overbought: ≥70, Neutral: 30-70")
    
    def _display_kdj_data(self, kdj_data: Dict[str, Any]):
        """Display KDJ analysis results"""
        st.subheader("📈 KDJ Analysis")
        
        if "error" in kdj_data:
            st.error(kdj_data["error"])
            return
        
        # Display current values
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("K Value", f"{kdj_data['k']}")
        with col2:
            st.metric("D Value", f"{kdj_data['d']}")
        with col3:
            st.metric("J Value", f"{kdj_data['j']}")
        with col4:
            signal_color = "green" if kdj_data['signal'] == "Oversold" else "red" if kdj_data['signal'] == "Overbought" else "orange"
            st.markdown(f"<div style='color: {signal_color}; font-weight: bold;'>{kdj_data['signal']}</div>", unsafe_allow_html=True)
        
        # Create KDJ chart
        fig = go.Figure()
        
        fig.add_trace(go.Scatter(
            x=kdj_data['dates'],
            y=kdj_data['k_values'],
            mode='lines',
            name='K Line',
            line=dict(color='blue')
        ))
        
        fig.add_trace(go.Scatter(
            x=kdj_data['dates'],
            y=kdj_data['d_values'],
            mode='lines',
            name='D Line',
            line=dict(color='red')
        ))
        
        fig.add_trace(go.Scatter(
            x=kdj_data['dates'],
            y=kdj_data['j_values'],
            mode='lines',
            name='J Line',
            line=dict(color='green')
        ))
        
        # Add overbought/oversold lines
        fig.add_hline(y=80, line_dash="dash", line_color="red", annotation_text="Overbought (80)")
        fig.add_hline(y=20, line_dash="dash", line_color="green", annotation_text="Oversold (20)")
        
        fig.update_layout(
            title="KDJ Indicator",
            xaxis_title="Date",
            yaxis_title="Value",
            height=400
        )
        
        st.plotly_chart(fig, use_container_width=True)
    
    def _display_macd_data(self, macd_data: Dict[str, Any]):
        """Display MACD analysis results"""
        st.subheader("📊 MACD Analysis")
        
        if "error" in macd_data:
            st.error(macd_data["error"])
            return
        
        # Display current values
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("MACD Line", f"{macd_data['macd']}")
        with col2:
            st.metric("Signal Line", f"{macd_data['signal']}")
        with col3:
            st.metric("Histogram", f"{macd_data['histogram']}")
        with col4:
            trend_color = "green" if macd_data['trend'] == "Bullish" else "red"
            st.markdown(f"<div style='color: {trend_color}; font-weight: bold;'>{macd_data['trend']}</div>", unsafe_allow_html=True)
        
        # Create MACD chart
        fig = make_subplots(rows=2, cols=1, shared_xaxes=True, 
                           vertical_spacing=0.03, subplot_titles=('MACD', 'Histogram'),
                           row_heights=[0.7, 0.3])
        
        # MACD lines
        fig.add_trace(go.Scatter(
            x=macd_data['dates'],
            y=macd_data['macd_values'],
            mode='lines',
            name='MACD Line',
            line=dict(color='blue')
        ), row=1, col=1)
        
        fig.add_trace(go.Scatter(
            x=macd_data['dates'],
            y=macd_data['signal_values'],
            mode='lines',
            name='Signal Line',
            line=dict(color='red')
        ), row=1, col=1)
        
        # Histogram
        colors = ['green' if val >= 0 else 'red' for val in macd_data['histogram_values']]
        fig.add_trace(go.Bar(
            x=macd_data['dates'],
            y=macd_data['histogram_values'],
            name='Histogram',
            marker_color=colors
        ), row=2, col=1)
        
        fig.update_layout(height=500, showlegend=True)
        st.plotly_chart(fig, use_container_width=True)
    
    def _display_rsi_data(self, rsi_data: Dict[str, Any]):
        """Display RSI analysis results"""
        st.subheader("📉 RSI Analysis")
        
        if "error" in rsi_data:
            st.error(rsi_data["error"])
            return
        
        # Display current value
        col1, col2 = st.columns(2)
        with col1:
            st.metric("RSI Value", f"{rsi_data['rsi']}")
        with col2:
            signal_color = "green" if rsi_data['signal'] == "Oversold" else "red" if rsi_data['signal'] == "Overbought" else "orange"
            st.markdown(f"<div style='color: {signal_color}; font-weight: bold;'>{rsi_data['signal']}</div>", unsafe_allow_html=True)
        
        # Create RSI chart
        fig = go.Figure()
        
        fig.add_trace(go.Scatter(
            x=rsi_data['dates'],
            y=rsi_data['rsi_values'],
            mode='lines',
            name='RSI',
            line=dict(color='purple')
        ))
        
        # Add overbought/oversold lines
        fig.add_hline(y=70, line_dash="dash", line_color="red", annotation_text="Overbought (70)")
        fig.add_hline(y=30, line_dash="dash", line_color="green", annotation_text="Oversold (30)")
        
        fig.update_layout(
            title="RSI Indicator",
            xaxis_title="Date",
            yaxis_title="RSI Value",
            yaxis_range=[0, 100],
            height=400
        )
        
        st.plotly_chart(fig, use_container_width=True) 