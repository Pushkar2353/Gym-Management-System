"""
Gym Management System - Main Application
Entry point for the Streamlit application.
"""

import streamlit as st
import logging

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Import core modules
from core.auth import initialize_session, is_authenticated, get_user_role
from core.config import config

# Page configuration must be first Streamlit command
st.set_page_config(
    page_title="Gym Management System",
    page_icon="🏋️",
    layout="wide",
    initial_sidebar_state="expanded"
)


def show_login_page():
    """Display login page."""
    # Check if should show registration
    if st.session_state.get('show_registration', False):
        from pages.registration_page import show as show_registration
        show_registration()
        return
    
    # Show login form
    from pages.login_page import show as show_login
    show_login()


def show_customer_dashboard():
    """Display customer dashboard."""
    from pages.customer_dashboard import show as show_dashboard
    show_dashboard()


def show_trainer_dashboard():
    """Display trainer dashboard."""
    from pages.trainer_dashboard import show as show_dashboard
    show_dashboard()


def show_admin_dashboard():
    """Display admin dashboard."""
    from pages.admin_dashboard import show as show_dashboard
    show_dashboard()


def main():
    """Main application entry point."""
    
    # Initialize session state
    initialize_session()
    
    # Check authentication
    if not is_authenticated():
        # Show login page
        show_login_page()
    else:
        # Route to appropriate dashboard based on role
        role = get_user_role()
        
        if role == 'customer':
            show_customer_dashboard()
        elif role == 'trainer':
            show_trainer_dashboard()
        elif role == 'admin':
            show_admin_dashboard()
        else:
            st.error("Invalid user role")
            logger.error(f"Invalid role: {role}")


if __name__ == "__main__":
    main()