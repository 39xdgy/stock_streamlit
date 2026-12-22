# 📊 Stock Analysis Dashboard - Streamlit App

A comprehensive web-based stock market analysis dashboard built with Streamlit, providing real-time stock data analysis, technical indicators, paper trading simulation, and market scanning capabilities.

## 🚀 Features

### 📈 Technical Analysis
- **Multiple Indicators**: RSI, MACD, KDJ (Stochastic Oscillator)
- **Interactive Charts**: Plotly-powered interactive charts with multiple timeframes
- **Real-time Data**: Live stock data from Yahoo Finance
- **Customizable Periods**: 1mo, 3mo, 6mo, 1y, 2y analysis periods

### 🎯 Paper Trading Simulation
- **Strategy Testing**: Test trading strategies with historical data
- **Performance Metrics**: Success rate, total returns, trade frequency
- **Realistic Execution**: Next-day open price execution simulation
- **Multiple Indicators**: Support for RSI, MACD, KDJ combinations

### 🔍 Market Scanner
- **Comprehensive Scanning**: Scan thousands of stocks across different market caps
- **Top Performers**: Find best performing stocks based on your criteria
- **Multiple Market Caps**: Mega-cap, large-cap, mid-cap, small-cap filtering
- **Customizable Criteria**: Sort by returns, success rate, trade frequency

### 📊 Trading Signals
- **Real-time Signals**: Get current buy/sell/hold recommendations
- **Multiple Stocks**: Analyze multiple stocks simultaneously
- **Custom Thresholds**: Adjustable indicator thresholds
- **Signal Summary**: Overview of all signals with color coding

### 👤 User Management
- **User Authentication**: Login and registration system
- **Personal Watchlists**: Save and manage your favorite stocks
- **Strategy Storage**: Save and manage trading strategies
- **User Profiles**: Personal dashboard and settings

## 🛠️ Installation

### Prerequisites
- Python 3.8 or higher
- Stock API running on localhost:8000 (see stock_api directory)

### Setup

1. **Clone the repository** (if not already done):
```bash
git clone <repository-url>
cd stock_application/stock_streamlit
```

2. **Install dependencies**:
```bash
pip install -r requirements.txt
```

3. **Start the Stock API** (in a separate terminal):
```bash
cd ../stock_api
pip install -r requirements.txt
uvicorn app.main:app --reload
```

4. **Run the Streamlit app**:
```bash
streamlit run app.py
```

The app will be available at: http://localhost:8501

## 📱 Usage

### Dashboard
- **Quick Analysis**: Enter any stock symbol for instant analysis
- **Market Overview**: View popular stocks with real-time data
- **Navigation**: Use the sidebar to navigate between different features

### Technical Analysis
1. Enter a stock symbol (e.g., AAPL, TSLA, MSFT)
2. Select analysis period and interval
3. Click "Analyze" to view technical indicators
4. Explore interactive charts for RSI, MACD, and KDJ

### Paper Trading
1. Enter stock symbol and select indicators
2. Set buy/sell thresholds
3. Choose analysis period
4. Click "Simulate Trading" to see results
5. Review performance metrics and trade history

### Market Scanner
1. Select buy/sell indicators
2. Choose market cap categories
3. Set minimum trades and sorting criteria
4. Click "Scan Market" to find top performers
5. Review results and performance charts

### Trading Signals
1. Enter multiple stock symbols (one per line)
2. Configure indicators and thresholds
3. Click "Get Signals" for current recommendations
4. Review color-coded signal summary

## 🎨 Interface Features

### Modern UI
- **Responsive Design**: Works on desktop and mobile devices
- **Interactive Charts**: Plotly-powered interactive visualizations
- **Color-coded Metrics**: Visual indicators for performance
- **Real-time Updates**: Live data updates and calculations

### Navigation
- **Sidebar Navigation**: Easy access to all features
- **Breadcrumb Navigation**: Clear page hierarchy
- **Quick Actions**: Fast access to common tasks

### Data Visualization
- **Candlestick Charts**: Traditional price charts
- **Technical Indicators**: Overlaid indicator charts
- **Performance Metrics**: Summary cards and statistics
- **Trade History**: Detailed trade logs and analysis

## 🔧 Configuration

### API Settings
The app connects to the Stock API running on `http://localhost:8000`. To change this:

1. Edit the `API_BASE_URL` variable in `app.py`
2. Update the URL to match your API server

### Display Settings
- **Default Period**: Set default analysis period
- **Default Interval**: Set default data interval
- **Chart Themes**: Customize chart appearance

## 📊 Data Sources

- **Stock Data**: Yahoo Finance (via yfinance)
- **Technical Indicators**: Calculated using pandas-ta and custom algorithms
- **Market Data**: Real-time and historical data from multiple sources

## 🚀 Performance

### Optimization Features
- **Caching**: Intelligent data caching for faster loading
- **Batch Processing**: Efficient handling of multiple stocks
- **Rate Limiting**: Respectful API usage with built-in delays
- **Error Handling**: Graceful error handling and user feedback

### Scalability
- **Concurrent Processing**: Multi-threaded market scanning
- **Memory Management**: Efficient data handling for large datasets
- **API Integration**: Seamless integration with the Stock API

## 🔒 Security

### Authentication
- **JWT Tokens**: Secure token-based authentication
- **Password Hashing**: bcrypt password encryption
- **Session Management**: Secure session handling

### Data Protection
- **Input Validation**: Comprehensive input sanitization
- **Error Handling**: Secure error messages
- **API Security**: Secure API communication

## 🐛 Troubleshooting

### Common Issues

1. **API Connection Error**:
   - Ensure the Stock API is running on localhost:8000
   - Check firewall settings
   - Verify API endpoints are accessible

2. **Data Loading Issues**:
   - Check internet connection
   - Verify stock symbols are valid
   - Try refreshing the page

3. **Performance Issues**:
   - Reduce the number of stocks in market scanner
   - Use shorter analysis periods
   - Check system resources

### Error Messages
- **"No data found"**: Stock symbol may be invalid or delisted
- **"API Error"**: Check API server status and connection
- **"Rate Limited"**: Wait a few minutes before retrying

## 📈 Future Enhancements

### Planned Features
- **Portfolio Management**: Track real portfolio positions
- **Advanced Analytics**: More sophisticated analysis tools
- **Real-time Alerts**: Price movement notifications
- **Strategy Backtesting**: Enhanced backtesting capabilities
- **Social Features**: Share strategies and insights

### Integration Opportunities
- **Broker Integration**: Connect to real trading accounts
- **News Integration**: Real-time news and sentiment analysis
- **Economic Data**: Macroeconomic indicators and analysis
- **Machine Learning**: AI-powered signal generation

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 📞 Support

For questions, issues, or feature requests:
- Check the documentation
- Review the troubleshooting section
- Create an issue on GitHub

---

**Stock Analysis Dashboard v1.0**  
Built with ❤️ using Streamlit and Python