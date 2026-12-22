"""
Market Scanner page for the Stock Analysis Dashboard
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import requests
import json
from typing import Dict, Any, List, Optional
from config import API_BASE_URL

class MarketScannerPage:
    """Market Scanner page functionality"""
    
    def __init__(self, session_state):
        self.session_state = session_state
    
    def show(self):
        """Show the market scanner page"""
        st.header("🔍 Market Scanner")
        
        # Scan configuration
        col1, col2 = st.columns(2)
        
        with col1:
            buy_indicator = st.selectbox("Buy Indicator:", ["rsi", "macd", "kdj"], key="ms_buy")
            sell_indicator = st.selectbox("Sell Indicator:", ["rsi", "macd", "kdj"], key="ms_sell")
            period = st.selectbox("Period:", ["1mo", "3mo", "6mo", "1y", "2y"], index=3, key="ms_period")
        
        with col2:
            market_cap = st.multiselect(
                "Market Cap:",
                ["mega_cap", "large_cap", "mid_cap", "small_cap", "micro_cap", "all"],
                default=["large_cap"]
            )
            top_n = st.number_input("Top N Results:", min_value=5, max_value=50, value=10)
            interval = st.selectbox("Interval:", ["1d", "1wk", "1mo"], index=0, key="ms_interval")
        
        # Advanced options
        with st.expander("Advanced Options"):
            col1, col2, col3 = st.columns(3)
            with col1:
                min_trades = st.number_input("Min Trades:", min_value=1, value=3)
            with col2:
                sort_by = st.selectbox("Sort By:", ["return_percentage", "success_rate", "total_trades", "avg_days_between_trades", "final_balance", "total_return"])
            with col3:
                sort_order = st.selectbox("Sort Order:", ["desc", "asc"])
        
        if st.button("🔍 Scan Market", type="primary"):
            self.scan_market(
                buy_indicator, sell_indicator, period, interval, market_cap, 
                top_n, min_trades, sort_by, sort_order
            )
    
    def scan_market(self, buy_indicator: str, sell_indicator: str, period: str, 
                   interval: str, market_cap: List[str], top_n: int, min_trades: int, 
                   sort_by: str, sort_order: str):
        """Scan market for best performing stocks using backend API"""
        st.info("🔍 Market scanning is a computationally intensive operation. This may take several minutes...")
        
        # Prepare request data
        request_data = {
            "buy_indicator": buy_indicator,
            "sell_indicator": sell_indicator,
            "period": period,
            "interval": interval,
            "min_trades": min_trades,
            "sort_by": sort_by,
            "sort_order": sort_order,
            "top_n": top_n,
            "market_cap": market_cap
        }
        
        st.info(f"📊 Scanning {', '.join(market_cap)} stocks...")
        
        # Call backend API
        with st.spinner("Scanning market..."):
            try:
                # Since the new API doesn't use Bearer tokens, make the call without auth headers
                
                # Debug: Show what we're sending
                st.info(f"🔍 Sending request to API: {json.dumps(request_data, indent=2)}")
                
                response = requests.post(
                    f"{API_BASE_URL}/market_scanner/scan",
                    json=request_data,
                    timeout=300  # 5 minutes timeout for market scan
                )
                
                if response.status_code == 200:
                    result = response.json()
                    
                    # Debug: Show what we received
                    st.info(f"📊 Received response: {len(result.get('top_results', []))} stocks found")
                    if result.get('top_results'):
                        stocks = [item['stock'] for item in result['top_results']]
                        st.info(f"🏆 Stocks found: {stocks}")
                    
                    self._display_scan_results(result)
                else:
                    error_data = response.json()
                    st.error(f"API Error: {error_data.get('detail', 'Unknown error')}")
                    
            except requests.exceptions.Timeout:
                st.error("⚠️ Request timed out. Market scanning can take several minutes. Please try again.")
            except requests.exceptions.RequestException as e:
                st.error(f"⚠️ Connection error: {str(e)}")
                st.info("💡 Make sure the Stock API is running on http://localhost:8000")
            except Exception as e:
                st.error(f"❌ Error during market scan: {str(e)}")
    
    def _display_scan_results(self, result: Dict[str, Any]):
        """Display market scan results"""
        if "error" in result:
            st.error(f"❌ Scan Error: {result['error']}")
            return
        
        # Display scan summary
        st.subheader("📊 Market Scan Results")
        
        scan_summary = result.get("scan_summary", {})
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("Stocks Scanned", scan_summary.get("total_stocks_scanned", "N/A"))
        with col2:
            st.metric("Successful Scans", scan_summary.get("successful_scans", "N/A"))
        with col3:
            st.metric("Failed Scans", scan_summary.get("failed_scans", "N/A"))
        with col4:
            st.metric("Results Returned", scan_summary.get("top_n_returned", "N/A"))
        
        # Display results table
        top_results = result.get("top_results", [])
        if top_results:
            # Convert to DataFrame for better display
            results_df = pd.DataFrame(top_results)
            
            # Format numeric columns
            if 'return_percentage' in results_df.columns:
                results_df['return_percentage'] = results_df['return_percentage'].round(2)
            if 'success_rate' in results_df.columns:
                results_df['success_rate'] = results_df['success_rate'].round(2)
            if 'avg_days_between_trades' in results_df.columns:
                results_df['avg_days_between_trades'] = results_df['avg_days_between_trades'].round(1)
            if 'final_balance' in results_df.columns:
                results_df['final_balance'] = results_df['final_balance'].round(2)
            if 'total_return' in results_df.columns:
                results_df['total_return'] = results_df['total_return'].round(2)
            
            # Enhanced results display
            st.subheader("🏆 Top Performers")
            
            # Create tabs for different views
            tab1, tab2, tab3 = st.tabs(["📊 Performance Charts", "💾 Save Results", "📋 Scan Details"])
            
            with tab1:
                # Enhanced visualizations
                self._create_enhanced_visualizations(results_df)
            
            with tab2:
                # Save functionality
                st.subheader("💾 Save to Watchlist")
                st.write("Save the top performing stocks to your personal watchlist for easy tracking.")
                
                if st.button("💾 Save all top stocks", type="primary"):
                    # Get the stock symbols from the results
                    stock_symbols = results_df['stock'].tolist()
                    
                    # Get username from current user
                    username = self.session_state.current_user.get('username', 'test')
                    
                    # Make the API call
                    try:
                        headers = {
                            "accept": "application/json",
                            "Content-Type": "application/json"
                        }
                        
                        payload = {
                            "stock_list": stock_symbols
                        }
                        
                        response = requests.put(
                            f"{API_BASE_URL}/auth/user/{username}/stock-list",
                            json=payload,
                            headers=headers,
                            timeout=10
                        )
                        
                        if response.status_code == 200:
                            st.success(f"✅ Successfully saved {len(stock_symbols)} stocks to your watchlist!")
                            st.info(f"📋 Saved stocks: {', '.join(stock_symbols)}")
                        else:
                            st.error(f"❌ Failed to save stocks. Status: {response.status_code}")
                            
                    except Exception as e:
                        st.error(f"❌ Error: {e}")
                
                # Show current stocks being saved
                st.write("**Stocks to be saved:**")
                for i, stock in enumerate(results_df['stock'].tolist(), 1):
                    st.write(f"{i}. **{stock}**")
            
            with tab3:
                # Scan details
                metadata = result.get("metadata", {})
                if metadata:
                    st.write("**Scan Configuration**")
                    col1, col2 = st.columns(2)
                    with col1:
                        st.write(f"**Buy Indicator:** {metadata.get('buy_indicator', 'N/A')}")
                        st.write(f"**Sell Indicator:** {metadata.get('sell_indicator', 'N/A')}")
                        st.write(f"**Period:** {metadata.get('period', 'N/A')}")
                        st.write(f"**Min Trades:** {metadata.get('min_trades', 'N/A')}")
                    with col2:
                        st.write(f"**Sort By:** {metadata.get('sort_by', 'N/A')}")
                        st.write(f"**Sort Order:** {metadata.get('sort_order', 'N/A')}")
                        st.write(f"**Market Cap Filter:** {metadata.get('market_cap_filter', 'N/A')}")
                        st.write(f"**Scan Type:** {metadata.get('scan_type', 'N/A')}")
                else:
                    st.info("No metadata available for this scan.")
        else:
            st.warning("⚠️ No results found matching your criteria. Try adjusting your parameters.")
    
    def _create_scan_visualizations(self, results_df: pd.DataFrame):
        """Create visualizations for scan results (legacy method - now uses enhanced version)"""
        # This method is kept for backward compatibility but now calls the enhanced version
        self._create_enhanced_visualizations(results_df)
    
    def _create_enhanced_visualizations(self, results_df: pd.DataFrame):
        """Create enhanced visualizations for scan results"""
        if results_df.empty:
            st.warning("No data available for visualization.")
            return
        
        # Debug: Show available columns
        st.info(f"🔍 Available columns: {list(results_df.columns)}")
        
        st.subheader("📊 Enhanced Performance Visualizations")
        
        # Extract data from nested structure
        extracted_data = []
        for _, row in results_df.iterrows():
            stock_data = {
                'stock': row.get('stock', 'Unknown'),
                'return_percentage': row.get('trading_summary', {}).get('return_percentage', 0),
                'success_rate': row.get('trading_summary', {}).get('success_rate', 0),
                'total_trades': row.get('trading_summary', {}).get('total_trades', 0),
                'avg_days_between_trades': row.get('trading_summary', {}).get('avg_days_between_trades', 0),
                'final_balance': row.get('trading_summary', {}).get('final_balance', 0),
                'total_profit': row.get('statistics', {}).get('total_profit', 0),
                'total_loss': row.get('statistics', {}).get('total_loss', 0),
                'avg_profit': row.get('statistics', {}).get('avg_profit', 0),
                'avg_loss': row.get('statistics', {}).get('avg_loss', 0),
                'max_profit': row.get('statistics', {}).get('max_profit', 0),
                'max_loss': row.get('statistics', {}).get('max_loss', 0),
                'avg_hold_days': row.get('statistics', {}).get('avg_hold_days', 0)
            }
            extracted_data.append(stock_data)
        
        # Create DataFrame from extracted data
        chart_df = pd.DataFrame(extracted_data)
        
        # Create tabs for different charts
        tab1, tab2, tab3, tab4, tab5 = st.tabs([
            "📈 Return Performance", 
            "📊 Success Rate Analysis", 
            "💰 Profit/Loss Analysis",
            "📅 Trading Frequency", 
            "📊 Summary Metrics"
        ])
        
        with tab1:
            # Return Performance Chart
            fig = px.bar(
                chart_df,
                x='stock',
                y='return_percentage',
                title="Top Stocks by Return Percentage",
                color='return_percentage',
                color_continuous_scale='RdYlGn',
                labels={'return_percentage': 'Return %', 'stock': 'Stock Symbol'}
            )
            fig.update_layout(height=500, xaxis_tickangle=-45)
            st.plotly_chart(fig, use_container_width=True)
            
            # Return vs Success Rate Scatter Plot
            fig2 = px.scatter(
                chart_df,
                x='return_percentage',
                y='success_rate',
                size='total_trades',
                color='return_percentage',
                hover_name='stock',
                title="Return % vs Success Rate (Size = Total Trades)",
                labels={'return_percentage': 'Return %', 'success_rate': 'Success Rate %', 'total_trades': 'Total Trades'}
            )
            fig2.update_layout(height=400)
            st.plotly_chart(fig2, use_container_width=True)
        
        with tab2:
            # Success Rate Chart
            fig = px.bar(
                chart_df,
                x='stock',
                y='success_rate',
                title="Success Rate by Stock",
                color='success_rate',
                color_continuous_scale='Blues',
                labels={'success_rate': 'Success Rate %', 'stock': 'Stock Symbol'}
            )
            fig.update_layout(height=500, xaxis_tickangle=-45)
            st.plotly_chart(fig, use_container_width=True)
            
            # Success Rate Distribution
            fig2 = px.histogram(
                chart_df,
                x='success_rate',
                title="Success Rate Distribution",
                nbins=10,
                labels={'success_rate': 'Success Rate %', 'count': 'Number of Stocks'}
            )
            fig2.update_layout(height=400)
            st.plotly_chart(fig2, use_container_width=True)
        
        with tab3:
            # Profit vs Loss Analysis
            fig = px.bar(
                chart_df,
                x='stock',
                y=['total_profit', 'total_loss'],
                title="Total Profit vs Loss by Stock",
                barmode='group',
                labels={'value': 'Amount ($)', 'stock': 'Stock Symbol', 'variable': 'Type'}
            )
            fig.update_layout(height=500, xaxis_tickangle=-45)
            st.plotly_chart(fig, use_container_width=True)
            
            # Average Profit vs Loss
            fig2 = px.scatter(
                chart_df,
                x='avg_profit',
                y='avg_loss',
                size='total_trades',
                color='return_percentage',
                hover_name='stock',
                title="Average Profit vs Average Loss (Size = Total Trades)",
                labels={'avg_profit': 'Average Profit ($)', 'avg_loss': 'Average Loss ($)', 'total_trades': 'Total Trades'}
            )
            fig2.update_layout(height=400)
            st.plotly_chart(fig2, use_container_width=True)
        
        with tab4:
            # Trading Frequency Chart
            fig = px.bar(
                chart_df,
                x='stock',
                y='avg_days_between_trades',
                title="Average Days Between Trades",
                color='avg_days_between_trades',
                color_continuous_scale='Viridis',
                labels={'avg_days_between_trades': 'Days Between Trades', 'stock': 'Stock Symbol'}
            )
            fig.update_layout(height=500, xaxis_tickangle=-45)
            st.plotly_chart(fig, use_container_width=True)
            
            # Hold Days vs Return
            fig2 = px.scatter(
                chart_df,
                x='avg_hold_days',
                y='return_percentage',
                size='total_trades',
                color='success_rate',
                hover_name='stock',
                title="Average Hold Days vs Return % (Size = Total Trades)",
                labels={'avg_hold_days': 'Average Hold Days', 'return_percentage': 'Return %', 'total_trades': 'Total Trades'}
            )
            fig2.update_layout(height=400)
            st.plotly_chart(fig2, use_container_width=True)
        
        with tab5:
            # Summary Metrics Table
            st.subheader("📊 Performance Summary")
            
            # Create summary metrics
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                st.metric("Average Return", f"{chart_df['return_percentage'].mean():.2f}%")
                st.metric("Best Return", f"{chart_df['return_percentage'].max():.2f}%")
                st.metric("Worst Return", f"{chart_df['return_percentage'].min():.2f}%")
            
            with col2:
                st.metric("Average Success Rate", f"{chart_df['success_rate'].mean():.2f}%")
                st.metric("Best Success Rate", f"{chart_df['success_rate'].max():.2f}%")
                st.metric("Total Trades", f"{chart_df['total_trades'].sum():.0f}")
            
            with col3:
                st.metric("Average Profit", f"${chart_df['total_profit'].mean():.2f}")
                st.metric("Total Profit", f"${chart_df['total_profit'].sum():.2f}")
                st.metric("Average Loss", f"${chart_df['total_loss'].mean():.2f}")
            
            with col4:
                st.metric("Average Hold Days", f"{chart_df['avg_hold_days'].mean():.1f}")
                st.metric("Average Days Between Trades", f"{chart_df['avg_days_between_trades'].mean():.1f}")
                st.metric("Stocks Analyzed", f"{len(chart_df)}")
            
            # Top performers table - show all results
            st.subheader("🏆 Top Performers")
            top_performers = chart_df[['stock', 'return_percentage', 'success_rate', 'total_trades']]
            st.dataframe(top_performers, use_container_width=True)
    
    def _update_user_stock_list(self, stock_list: List[str]) -> bool:
        """Update user's stock list using the PUT endpoint"""
        try:
            headers = {
                "accept": "application/json",
                "Content-Type": "application/json"
            }
            
            # Get username from current user
            username = self.session_state.current_user.get('username', 'test')
            
            payload = {
                "stock_list": stock_list
            }
            
            # Debug: Show the API call details
            api_url = f"{API_BASE_URL}/auth/user/{username}/stock-list"
            st.info(f"🌐 Making API call to: {api_url}")
            st.info(f"📦 Payload: {payload}")
            
            response = requests.put(
                api_url,
                json=payload,
                headers=headers,
                timeout=10
            )
            
            # Debug: Show the response
            st.info(f"📡 Response status: {response.status_code}")
            if response.status_code != 200:
                st.error(f"📡 Response content: {response.text}")
            
            return response.status_code == 200
        except Exception as e:
            st.error(f"❌ Error updating stock list: {e}")
            print(f"Error updating stock list: {e}")
            return False
    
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