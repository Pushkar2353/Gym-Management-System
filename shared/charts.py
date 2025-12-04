"""
Chart Components
Reusable chart components using Streamlit native charts.
"""

import streamlit as st
import pandas as pd


def show_line_chart(data, x_col, y_col, title=None):
    """Display line chart."""
    if title:
        st.subheader(title)
    
    if not data:
        st.info("No data available for chart")
        return
    
    df = pd.DataFrame(data)
    if x_col in df.columns and y_col in df.columns:
        df = df.set_index(x_col)
        st.line_chart(df[y_col])
    else:
        st.warning("Chart data not available")


def show_bar_chart(data, x_col, y_col, title=None):
    """Display bar chart."""
    if title:
        st.subheader(title)
    
    if not data:
        st.info("No data available for chart")
        return
    
    df = pd.DataFrame(data)
    if x_col in df.columns and y_col in df.columns:
        df = df.set_index(x_col)
        st.bar_chart(df[y_col])
    else:
        st.warning("Chart data not available")


def show_area_chart(data, x_col, y_col, title=None):
    """Display area chart."""
    if title:
        st.subheader(title)
    
    if not data:
        st.info("No data available for chart")
        return
    
    df = pd.DataFrame(data)
    if x_col in df.columns and y_col in df.columns:
        df = df.set_index(x_col)
        st.area_chart(df[y_col])
    else:
        st.warning("Chart data not available")


def show_progress_chart(data, title="Progress Over Time"):
    """Display workout progress chart."""
    if title:
        st.subheader(title)
    
    if not data or len(data) == 0:
        st.info("No workout data available yet. Start logging workouts to see your progress!")
        return
    
    df = pd.DataFrame(data)
    
    # Convert workout_date to datetime if it's not already
    if 'workout_date' in df.columns:
        df['workout_date'] = pd.to_datetime(df['workout_date'])
        df = df.set_index('workout_date')
        
        # Show multiple metrics if available
        chart_cols = []
        if 'workouts' in df.columns:
            chart_cols.append('workouts')
        if 'calories' in df.columns:
            chart_cols.append('calories')
        
        if chart_cols:
            st.line_chart(df[chart_cols])
        else:
            st.warning("No chart data available")