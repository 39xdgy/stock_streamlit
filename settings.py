"""
Settings page for the Stock Analysis Dashboard
"""

import streamlit as st
import requests
from typing import Dict, Any, Optional
from config import API_BASE_URL

class SettingsPage:
    """Settings page functionality"""
    
    def __init__(self, session_state):
        self.session_state = session_state
    
    def show(self):
        """Show the settings page"""
        st.header("⚙️ Settings")
        
        # Check if user is authenticated
        if not self.session_state.authenticated:
            st.error("Please login to access settings.")
            return
        
        # App settings
        self._show_app_settings()
        
        # API settings
        self._show_api_settings()
        
        # Display settings
        self._show_display_settings()
        
        # Data settings
        self._show_data_settings()
        
        # About section
        self._show_about_section()
    
    def _show_app_settings(self):
        """Show application settings"""
        st.subheader("🔧 Application Settings")
        
        col1, col2 = st.columns(2)
        
        with col1:
            # Theme selection
            theme = st.selectbox(
                "Theme:",
                ["Light", "Dark", "Auto"],
                index=0,
                help="Choose the application theme"
            )
            
            # Language selection
            language = st.selectbox(
                "Language:",
                ["English", "Spanish", "French", "German"],
                index=0,
                help="Choose the application language"
            )
            
            # Timezone selection
            timezone = st.selectbox(
                "Timezone:",
                ["UTC", "EST", "PST", "GMT", "CET"],
                index=0,
                help="Choose your timezone"
            )
        
        with col2:
            # Auto-refresh settings
            auto_refresh = st.checkbox("Auto-refresh data", value=True)
            refresh_interval = st.selectbox(
                "Refresh Interval:",
                ["30 seconds", "1 minute", "5 minutes", "15 minutes"],
                index=1,
                disabled=not auto_refresh
            )
            
            # Default period
            default_period = st.selectbox(
                "Default Analysis Period:",
                ["1mo", "3mo", "6mo", "1y", "2y"],
                index=2
            )
        
        # Save app settings
        if st.button("💾 Save App Settings"):
            self._save_app_settings(theme, language, timezone, auto_refresh, refresh_interval, default_period)
    
    def _show_api_settings(self):
        """Show API settings"""
        st.subheader("🌐 API Settings")
        
        # API connection status
        api_status = self._check_api_connection()
        
        col1, col2 = st.columns(2)
        
        with col1:
            if api_status:
                st.success("✅ Backend API Connected")
            else:
                st.error("❌ Backend API Not Connected")
            
            # API base URL (read-only for now)
            st.text_input(
                "API Base URL:",
                value="http://localhost:8000/api/v1",
                disabled=True,
                help="Backend API base URL"
            )
        
        with col2:
            # API timeout settings
            api_timeout = st.number_input(
                "API Timeout (seconds):",
                min_value=5,
                max_value=300,
                value=30,
                step=5
            )
            
            # Retry settings
            max_retries = st.number_input(
                "Max Retries:",
                min_value=1,
                max_value=10,
                value=3,
                step=1
            )
        
        # Test API connection
        if st.button("🔍 Test API Connection"):
            self._test_api_connection()
        
        # API documentation link
        st.markdown("📚 [API Documentation](http://localhost:8000/docs)")
    
    def _show_display_settings(self):
        """Show display settings"""
        st.subheader("📊 Display Settings")
        
        col1, col2 = st.columns(2)
        
        with col1:
            # Chart settings
            chart_height = st.number_input(
                "Default Chart Height:",
                min_value=300,
                max_value=800,
                value=400,
                step=50
            )
            
            # Color scheme
            color_scheme = st.selectbox(
                "Color Scheme:",
                ["Default", "High Contrast", "Colorblind Friendly"],
                index=0
            )
            
            # Show grid lines
            show_grid = st.checkbox("Show Grid Lines", value=True)
        
        with col2:
            # Data table settings
            rows_per_page = st.selectbox(
                "Rows per Page:",
                [10, 25, 50, 100],
                index=1
            )
            
            # Show row numbers
            show_row_numbers = st.checkbox("Show Row Numbers", value=False)
            
            # Compact mode
            compact_mode = st.checkbox("Compact Mode", value=False)
        
        # Save display settings
        if st.button("💾 Save Display Settings"):
            self._save_display_settings(chart_height, color_scheme, show_grid, rows_per_page, show_row_numbers, compact_mode)
    
    def _show_data_settings(self):
        """Show data settings"""
        st.subheader("📈 Data Settings")
        
        col1, col2 = st.columns(2)
        
        with col1:
            # Data source preferences
            preferred_data_source = st.selectbox(
                "Preferred Data Source:",
                ["Backend API", "Local Analysis", "Auto"],
                index=0,
                help="Choose preferred data source when both are available"
            )
            
            # Cache settings
            enable_cache = st.checkbox("Enable Data Caching", value=True)
            cache_duration = st.selectbox(
                "Cache Duration:",
                ["5 minutes", "15 minutes", "1 hour", "1 day"],
                index=1,
                disabled=not enable_cache
            )
        
        with col2:
            # Data quality settings
            min_data_points = st.number_input(
                "Minimum Data Points:",
                min_value=10,
                max_value=1000,
                value=100,
                step=10
            )
            
            # Data validation
            validate_data = st.checkbox("Validate Data Quality", value=True)
            
            # Auto-clean data
            auto_clean = st.checkbox("Auto-clean Data", value=True)
        
        # Data management
        with st.expander("🗄️ Data Management"):
            col1, col2 = st.columns(2)
            
            with col1:
                if st.button("🗑️ Clear Cache"):
                    self._clear_cache()
                
                if st.button("📊 Export Settings"):
                    self._export_settings()
            
            with col2:
                if st.button("📥 Import Settings"):
                    st.info("Import functionality would be implemented here")
                
                if st.button("🔄 Reset to Defaults"):
                    self._reset_to_defaults()
        
        # Save data settings
        if st.button("💾 Save Data Settings"):
            self._save_data_settings(preferred_data_source, enable_cache, cache_duration, min_data_points, validate_data, auto_clean)
    
    def _show_about_section(self):
        """Show about section"""
        st.subheader("ℹ️ About")
        
        # App information
        st.write("**Stock Analysis Dashboard**")
        st.write("A comprehensive stock market analysis tool built with Streamlit and FastAPI.")
        
        # Version information
        col1, col2 = st.columns(2)
        
        with col1:
            st.write("**Version:** 1.0.0")
            st.write("**Build Date:** 2024-01-01")
            st.write("**Python Version:** 3.9+")
        
        with col2:
            st.write("**Frontend:** Streamlit")
            st.write("**Backend:** FastAPI")
            st.write("**Database:** MongoDB")
        
        # Dependencies
        with st.expander("📦 Dependencies"):
            dependencies = {
                "Frontend": ["streamlit", "pandas", "plotly"],
                "Backend": ["fastapi", "uvicorn", "pydantic", "motor", "pymongo"]
            }
            
            for category, deps in dependencies.items():
                st.write(f"**{category}:**")
                for dep in deps:
                    st.write(f"  - {dep}")
        
        # Contact information
        st.markdown("---")
        st.write("**Contact:** support@stockanalysis.com")
        st.write("**Documentation:** [GitHub Wiki](https://github.com/stockanalysis)")
        st.write("**Issues:** [GitHub Issues](https://github.com/stockanalysis/issues)")
    
    def _check_api_connection(self) -> bool:
        """Check if the API is available"""
        try:
            response = requests.get(f"{API_BASE_URL.replace('/api/v1', '')}/", timeout=5)
            return response.status_code == 200
        except:
            return False
    
    def _test_api_connection(self):
        """Test API connection"""
        try:
            response = requests.get(f"{API_BASE_URL.replace('/api/v1', '')}/", timeout=10)
            
            if response.status_code == 200:
                st.success("✅ API connection successful!")
                st.json(response.json())
            else:
                st.error(f"❌ API connection failed: {response.status_code}")
                
        except Exception as e:
            st.error(f"❌ API connection error: {str(e)}")
    
    def _save_app_settings(self, theme: str, language: str, timezone: str, auto_refresh: bool, refresh_interval: str, default_period: str):
        """Save application settings"""
        try:
            # Since the new API doesn't use Bearer tokens, make the call without auth headers
            
            settings_data = {
                "theme": theme,
                "language": language,
                "timezone": timezone,
                "auto_refresh": auto_refresh,
                "refresh_interval": refresh_interval,
                "default_period": default_period
            }
            
            response = requests.post(
                f"{API_BASE_URL}/user/settings/app",
                json=settings_data,
                timeout=10
            )
            
            if response.status_code == 200:
                st.success("✅ App settings saved successfully")
            else:
                st.error(f"Failed to save app settings: {response.json().get('detail', 'Unknown error')}")
                
        except Exception as e:
            st.error(f"Error saving app settings: {e}")
    
    def _save_display_settings(self, chart_height: int, color_scheme: str, show_grid: bool, rows_per_page: int, show_row_numbers: bool, compact_mode: bool):
        """Save display settings"""
        try:
            # Since the new API doesn't use Bearer tokens, make the call without auth headers
            
            settings_data = {
                "chart_height": chart_height,
                "color_scheme": color_scheme,
                "show_grid": show_grid,
                "rows_per_page": rows_per_page,
                "show_row_numbers": show_row_numbers,
                "compact_mode": compact_mode
            }
            
            response = requests.post(
                f"{API_BASE_URL}/user/settings/display",
                json=settings_data,
                timeout=10
            )
            
            if response.status_code == 200:
                st.success("✅ Display settings saved successfully")
            else:
                st.error(f"Failed to save display settings: {response.json().get('detail', 'Unknown error')}")
                
        except Exception as e:
            st.error(f"Error saving display settings: {e}")
    
    def _save_data_settings(self, preferred_data_source: str, enable_cache: bool, cache_duration: str, min_data_points: int, validate_data: bool, auto_clean: bool):
        """Save data settings"""
        try:
            # Since the new API doesn't use Bearer tokens, make the call without auth headers
            
            settings_data = {
                "preferred_data_source": preferred_data_source,
                "enable_cache": enable_cache,
                "cache_duration": cache_duration,
                "min_data_points": min_data_points,
                "validate_data": validate_data,
                "auto_clean": auto_clean
            }
            
            response = requests.post(
                f"{API_BASE_URL}/user/settings/data",
                json=settings_data,
                timeout=10
            )
            
            if response.status_code == 200:
                st.success("✅ Data settings saved successfully")
            else:
                st.error(f"Failed to save data settings: {response.json().get('detail', 'Unknown error')}")
                
        except Exception as e:
            st.error(f"Error saving data settings: {e}")
    
    def _clear_cache(self):
        """Clear application cache"""
        try:
            # Since the new API doesn't use Bearer tokens, make the call without auth headers
            response = requests.post(
                f"{API_BASE_URL}/user/settings/clear-cache",
                timeout=10
            )
            
            if response.status_code == 200:
                st.success("✅ Cache cleared successfully")
            else:
                st.error(f"Failed to clear cache: {response.json().get('detail', 'Unknown error')}")
                
        except Exception as e:
            st.error(f"Error clearing cache: {e}")
    
    def _export_settings(self):
        """Export user settings"""
        try:
            # Since the new API doesn't use Bearer tokens, make the call without auth headers
            response = requests.get(
                f"{API_BASE_URL}/user/settings/export",
                timeout=10
            )
            
            if response.status_code == 200:
                settings_data = response.json()
                
                # Create download button
                import json
                st.download_button(
                    label="📥 Download Settings (JSON)",
                    data=json.dumps(settings_data, indent=2),
                    file_name="user_settings.json",
                    mime="application/json"
                )
            else:
                st.error(f"Failed to export settings: {response.json().get('detail', 'Unknown error')}")
                
        except Exception as e:
            st.error(f"Error exporting settings: {e}")
    
    def _reset_to_defaults(self):
        """Reset settings to defaults"""
        if st.button("⚠️ Confirm Reset to Defaults", type="secondary"):
            try:
                # Since the new API doesn't use Bearer tokens, make the call without auth headers
                response = requests.post(
                    f"{API_BASE_URL}/user/settings/reset",
                    timeout=10
                )
                
                if response.status_code == 200:
                    st.success("✅ Settings reset to defaults successfully")
                    st.rerun()
                else:
                    st.error(f"Failed to reset settings: {response.json().get('detail', 'Unknown error')}")
                    
            except Exception as e:
                st.error(f"Error resetting settings: {e}") 