"""
Shared UI Components
Reusable components for all pages.
"""

import streamlit as st
from core.auth import logout, get_user_role
import pandas as pd


def show_header(title, subtitle=None):
    """Display page header."""
    st.title(title)
    if subtitle:
        st.markdown(f"*{subtitle}*")
    st.divider()


def show_sidebar():
    """Display common sidebar navigation."""
    with st.sidebar:
        st.markdown(f"### 👤 {st.session_state.get('name', 'User')}")
        st.markdown(f"**Role:** {st.session_state.get('role', 'N/A').title()}")
        st.markdown(f"**Email:** {st.session_state.get('email', 'N/A')}")
        
        st.divider()
        
        # Logout button
        if st.button("🚪 Logout", use_container_width=True, type="secondary"):
            logout()
            st.rerun()


def show_metric_card(label, value, delta=None, help_text=None):
    """Display a metric card."""
    st.metric(label=label, value=value, delta=delta, help=help_text)


def show_stats_row(stats):
    """
    Display a row of statistics.
    
    Args:
        stats: List of dicts with 'label', 'value', 'delta' (optional)
    """
    cols = st.columns(len(stats))
    for col, stat in zip(cols, stats):
        with col:
            st.metric(
                label=stat['label'],
                value=stat['value'],
                delta=stat.get('delta'),
                help=stat.get('help')
            )


def show_data_table(data, columns=None, key=None):
    """Display data as a formatted table."""
    if not data:
        st.info("No data available")
        return
    
    df = pd.DataFrame(data)
    
    if columns:
        df = df[columns]
    
    st.dataframe(df, use_container_width=True, hide_index=True, key=key)


def show_success_message(message):
    """Show success message."""
    st.success(f"✅ {message}")


def show_error_message(message):
    """Show error message."""
    st.error(f"❌ {message}")


def show_info_message(message):
    """Show info message."""
    st.info(f"ℹ️ {message}")


def show_warning_message(message):
    """Show warning message."""
    st.warning(f"⚠️ {message}")


def confirm_action(message, key):
    """Show confirmation dialog."""
    return st.checkbox(message, key=key)


def show_empty_state(icon, title, message, action_label=None, action_callback=None):
    """Display empty state."""
    st.markdown(f"""
    <div style='text-align: center; padding: 3rem;'>
        <h1 style='font-size: 4rem;'>{icon}</h1>
        <h3>{title}</h3>
        <p style='color: #666;'>{message}</p>
    </div>
    """, unsafe_allow_html=True)
    
    if action_label and action_callback:
        col1, col2, col3 = st.columns([1, 1, 1])
        with col2:
            if st.button(action_label, use_container_width=True):
                action_callback()