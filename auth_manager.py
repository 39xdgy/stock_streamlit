"""
Authentication manager for the Stock Analysis Dashboard
"""

import streamlit as st
import requests
from datetime import datetime
from config import API_BASE_URL

class AuthManager:
    """Manages user authentication and session state"""
    
    def __init__(self, session_state):
        self.session_state = session_state
        self._initialize_session_state()
    
    def _initialize_session_state(self):
        """Initialize session state variables with default values"""
        defaults = {
            'authenticated': False,
            'access_token': None,
            'current_user': None,
            'show_quick_analysis': False,
            'quick_analysis_symbol': None
        }
        
        for key, default_value in defaults.items():
            if key not in self.session_state:
                self.session_state[key] = default_value
    
    def is_authenticated(self) -> bool:
        """Check if user is authenticated"""
        return self.session_state.authenticated
    
    def show_login_page(self):
        """Show login/register page"""
        st.markdown('<h1 class="main-header">🔐 Stock Analysis Dashboard</h1>', unsafe_allow_html=True)
        
        # Create tabs for login and register
        tab1, tab2 = st.tabs(["🔐 Login", "📝 Register"])
        
        with tab1:
            self._login_tab()
        
        with tab2:
            self._register_tab()
    
    def _login_tab(self):
        """Login tab"""
        st.subheader("🔐 Login")
        
        username = st.text_input("Username:")
        password = st.text_input("Password:", type="password")
        
        col1, col2 = st.columns([1, 1])
        with col1:
            if st.button("Login", type="primary"):
                if username and password:
                    success, message = self._authenticate_user(username, password)
                    if success:
                        st.success("Login successful!")
                        st.rerun()
                    else:
                        st.error(f"Login failed: {message}")
                else:
                    st.error("Please enter username and password")
        
        with col2:
            if st.button("Forgot Password?"):
                st.info("Password reset functionality would be implemented here")
    
    def _register_tab(self):
        """Register tab"""
        st.subheader("📝 Register")
        
        username = st.text_input("Username:", key="reg_username")
        password = st.text_input("Password:", type="password", key="reg_password")
        confirm_password = st.text_input("Confirm Password:", type="password")
        
        if st.button("Register", type="primary"):
            if username and password and confirm_password:
                if password == confirm_password:
                    success, message = self._register_user(username, password)
                    if success:
                        st.success("Registration successful! You can now login.")
                    else:
                        st.error(f"Registration failed: {message}")
                else:
                    st.error("Passwords do not match")
            else:
                st.error("Please fill in all fields")
    
    def _authenticate_user(self, username: str, password: str) -> tuple[bool, str]:
        """Authenticate user with backend API"""
        try:
            # Prepare login data
            login_data = {
                "username": username,
                "password": password
            }
            
            # Make API call to login endpoint
            headers = {
                "accept": "application/json",
                "Content-Type": "application/json"
            }
            
            response = requests.post(
                f"{API_BASE_URL}/auth/login",
                json=login_data,  # Send as JSON instead of form data
                headers=headers,
                timeout=10
            )
            
            if response.status_code == 200:
                data = response.json()
                
                # Check if we have user data in the response
                user_data = data.get("user")
                if user_data:
                    # Store authentication info
                    self.session_state.authenticated = True
                    self.session_state.access_token = None  # No token in new API
                    self.session_state.current_user = user_data
                    
                    return True, "Login successful"
                else:
                    return False, "No user data received"
            else:
                error_data = response.json()
                return False, error_data.get("detail", "Login failed")
                
        except requests.exceptions.RequestException as e:
            return False, f"Connection error: {str(e)}"
        except Exception as e:
            return False, f"Error: {str(e)}"
    
    def _register_user(self, username: str, password: str) -> tuple[bool, str]:
        """Register user with backend API"""
        try:
            # Prepare registration data
            register_data = {
                "username": username,
                "password": password
            }
            
            # Make API call to register endpoint
            response = requests.post(
                f"{API_BASE_URL}/auth/register",
                json=register_data,
                timeout=10
            )
            
            if response.status_code == 200:
                return True, "Registration successful"
            else:
                error_data = response.json()
                return False, error_data.get("detail", "Registration failed")
                
        except requests.exceptions.RequestException as e:
            return False, f"Connection error: {str(e)}"
        except Exception as e:
            return False, f"Error: {str(e)}"
    
    def _get_current_user_info(self, access_token: str = None) -> dict:
        """Get current user information from API"""
        try:
            # Since the new API doesn't use Bearer tokens, we'll return the stored user data
            # or make a call without authentication headers
            if self.session_state.current_user:
                return self.session_state.current_user
            
            # If no stored user data, try to get it from the API without auth
            response = requests.get(
                f"{API_BASE_URL}/auth/me",
                timeout=10
            )
            
            if response.status_code == 200:
                return response.json()
            else:
                return None
                
        except Exception as e:
            print(f"Error getting user info: {e}")
            return None
    
    def logout(self):
        """Logout user"""
        self.session_state.authenticated = False
        self.session_state.access_token = None
        self.session_state.current_user = None
    
    def refresh_user_data(self) -> dict:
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
    
    def check_api_connection(self) -> bool:
        """Check if the API is available"""
        try:
            response = requests.get(f"{API_BASE_URL.replace('/api/v1', '')}/", timeout=5)
            return response.status_code == 200
        except:
            return False 