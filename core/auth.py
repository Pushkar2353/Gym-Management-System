"""
Authentication Module
Handles user authentication and session management.
"""

import streamlit as st
from datetime import datetime
from core.database import get_db_connection
from core.utils import hash_password, verify_password
import logging

logger = logging.getLogger(__name__)


def initialize_session():
    """Initialize session state variables."""
    if 'authenticated' not in st.session_state:
        st.session_state.authenticated = False
    if 'user_id' not in st.session_state:
        st.session_state.user_id = None
    if 'email' not in st.session_state:
        st.session_state.email = None
    if 'role' not in st.session_state:
        st.session_state.role = None
    if 'role_id' not in st.session_state:
        st.session_state.role_id = None
    if 'member_id' not in st.session_state:
        st.session_state.member_id = None
    if 'trainer_id' not in st.session_state:
        st.session_state.trainer_id = None
    if 'name' not in st.session_state:
        st.session_state.name = None


def login(email: str, password: str) -> tuple:
    """
    Authenticate user with email and password.
    
    Args:
        email: User email
        password: Plain text password
        
    Returns:
        Tuple of (success: bool, user_data: dict or error_message: str)
    """
    connection = None
    cursor = None
    
    try:
        # Get database connection
        connection = get_db_connection()
        if not connection:
            return (False, "Database connection failed")
        
        cursor = connection.cursor(dictionary=True)
        
        # Get user with role information
        query = """
        SELECT 
            u.user_id,
            u.email,
            u.password_hash,
            u.role_id,
            u.is_active,
            r.role_name
        FROM user u
        JOIN role r ON u.role_id = r.role_id
        WHERE u.email = %s
        """
        
        cursor.execute(query, (email,))
        user = cursor.fetchone()
        
        if not user:
            return (False, "Invalid email or password")
        
        if not user['is_active']:
            return (False, "Account is inactive")
        
        # Verify password
        if not verify_password(password, user['password_hash']):
            return (False, "Invalid email or password")
        
        # Update last login
        update_query = "UPDATE user SET last_login = NOW() WHERE user_id = %s"
        cursor.execute(update_query, (user['user_id'],))
        connection.commit()
        
        # Get additional user information based on role
        name = email  # Default name
        member_id = None
        trainer_id = None
        
        if user['role_name'] == 'customer':
            # Get member information
            member_query = """
            SELECT member_id, first_name, last_name
            FROM member
            WHERE user_id = %s
            """
            cursor.execute(member_query, (user['user_id'],))
            member = cursor.fetchone()
            
            if member:
                member_id = member['member_id']
                name = f"{member['first_name']} {member['last_name']}"
        
        elif user['role_name'] == 'trainer':
            # Get trainer information
            trainer_query = """
            SELECT trainer_id, first_name, last_name
            FROM trainer
            WHERE user_id = %s
            """
            cursor.execute(trainer_query, (user['user_id'],))
            trainer = cursor.fetchone()
            
            if trainer:
                trainer_id = trainer['trainer_id']
                name = f"{trainer['first_name']} {trainer['last_name']}"
        
        elif user['role_name'] == 'admin':
            name = "Administrator"
        
        # Set session state
        st.session_state.authenticated = True
        st.session_state.user_id = user['user_id']
        st.session_state.email = user['email']
        st.session_state.role = user['role_name']
        st.session_state.role_id = user['role_id']
        st.session_state.member_id = member_id
        st.session_state.trainer_id = trainer_id
        st.session_state.name = name
        
        user_data = {
            'user_id': user['user_id'],
            'email': user['email'],
            'role': user['role_name'],
            'name': name,
            'member_id': member_id,
            'trainer_id': trainer_id
        }
        
        return (True, user_data)
        
    except Exception as e:
        logger.error(f"Login error: {str(e)}")
        return (False, "Login failed. Please try again.")
        
    finally:
        if cursor:
            cursor.close()
        if connection:
            connection.close()


def logout():
    """Logout current user and clear session."""
    st.session_state.clear()
    initialize_session()


def is_authenticated() -> bool:
    """Check if user is authenticated."""
    return st.session_state.get('authenticated', False)


def get_user_id() -> int:
    """Get current user ID."""
    return st.session_state.get('user_id')


def get_user_role() -> str:
    """Get current user role."""
    return st.session_state.get('role')


def get_member_id() -> int:
    """Get current member ID (if user is a member)."""
    return st.session_state.get('member_id')


def get_trainer_id() -> int:
    """Get current trainer ID (if user is a trainer)."""
    return st.session_state.get('trainer_id')


def require_auth(required_role=None):
    """
    Decorator to require authentication for a function.
    
    Args:
        required_role: Required role (optional)
    """
    def decorator(func):
        def wrapper(*args, **kwargs):
            if not is_authenticated():
                st.error("Please log in to access this page")
                st.stop()
            
            if required_role and get_user_role() != required_role:
                st.error("You don't have permission to access this page")
                st.stop()
            
            return func(*args, **kwargs)
        return wrapper
    return decorator