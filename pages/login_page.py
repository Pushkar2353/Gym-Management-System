"""
Login Page
User authentication with clean, professional design.
"""

import streamlit as st
from core.auth import login


def show():
    """Display login page."""
    
    # Check if should show registration
    if st.session_state.get('show_registration', False):
        return  # Let app.py handle registration
    
    # Simple, Clean CSS - NO DARK MODE ISSUES
    st.markdown("""
    <style>
    /* Clean white background */
    .stApp {
        background-color: #f5f5f5;
    }
    
    /* Main content area */
    .main {
        background-color: #f5f5f5;
    }
    
    /* Headers - black text */
    .main h1 {
        color: #1e1e1e !important;
        font-size: 2.5rem !important;
        font-weight: 800 !important;
        text-align: center !important;
        margin-bottom: 0.5rem !important;
    }
    
    .main h2 {
        color: #666666 !important;
        font-size: 1.2rem !important;
        font-weight: 400 !important;
        text-align: center !important;
        margin-bottom: 2rem !important;
    }
    
    .main h3 {
        color: #1e1e1e !important;
        font-size: 1.3rem !important;
        font-weight: 700 !important;
        margin-bottom: 1rem !important;
    }
    
    /* Form container */
    .stForm {
        background: white !important;
        padding: 2.5rem !important;
        border-radius: 20px !important;
        box-shadow: 0 5px 20px rgba(0, 0, 0, 0.1) !important;
        border: 1px solid #e0e0e0 !important;
    }
    
    /* Input fields */
    .stTextInput > div > div > input {
        background-color: #fafafa !important;
        border: 2px solid #e0e0e0 !important;
        border-radius: 12px !important;
        padding: 14px 18px !important;
        font-size: 16px !important;
        color: #1e1e1e !important;
    }
    
    .stTextInput > div > div > input:focus {
        border-color: #ff4444 !important;
        background-color: white !important;
        box-shadow: 0 0 0 3px rgba(255, 68, 68, 0.1) !important;
    }
    
    .stTextInput > div > div > input::placeholder {
        color: #999999 !important;
    }
    
    /* Input labels */
    .stTextInput label {
        color: #1e1e1e !important;
        font-weight: 600 !important;
        font-size: 14px !important;
    }
    
    /* Checkbox */
    .stCheckbox label {
        color: #1e1e1e !important;
        font-weight: 500 !important;
    }
    
    /* Login button - RED */
    .stFormSubmitButton > button {
        background: linear-gradient(135deg, #ff4444 0%, #cc0000 100%) !important;
        color: white !important;
        font-size: 16px !important;
        font-weight: 700 !important;
        padding: 14px 40px !important;
        border-radius: 12px !important;
        border: none !important;
        box-shadow: 0 4px 15px rgba(255, 68, 68, 0.3) !important;
        text-transform: uppercase !important;
        letter-spacing: 1px !important;
    }
    
    .stFormSubmitButton > button:hover {
        background: linear-gradient(135deg, #cc0000 0%, #990000 100%) !important;
        transform: translateY(-2px) !important;
        box-shadow: 0 6px 20px rgba(255, 68, 68, 0.4) !important;
    }
    
    /* Register button - WHITE with border */
    .stButton > button {
        background-color: white !important;
        color: #1e1e1e !important;
        font-weight: 600 !important;
        border: 2px solid #1e1e1e !important;
        border-radius: 12px !important;
        padding: 12px 30px !important;
    }
    
    .stButton > button:hover {
        background-color: #1e1e1e !important;
        color: white !important;
        transform: translateY(-2px) !important;
    }
    
    /* Success message - GREEN */
    .stSuccess {
        background-color: #d4edda !important;
        color: #155724 !important;
        border: 2px solid #c3e6cb !important;
        border-radius: 12px !important;
        padding: 1rem !important;
        font-weight: 600 !important;
    }
    
    /* Error message - RED */
    .stError {
        background-color: #f8d7da !important;
        color: #721c24 !important;
        border: 2px solid #f5c6cb !important;
        border-radius: 12px !important;
        padding: 1rem !important;
        font-weight: 600 !important;
    }
    
    /* Info box */
    .stInfo {
        background-color: #d1ecf1 !important;
        color: #0c5460 !important;
        border: 2px solid #bee5eb !important;
        border-radius: 12px !important;
        padding: 1rem !important;
    }
    
    /* Divider */
    hr {
        margin: 2rem 0 !important;
        border: 0 !important;
        border-top: 2px solid #e0e0e0 !important;
    }
    
    /* Expander */
    .streamlit-expanderHeader {
        background-color: white !important;
        border: 2px solid #e0e0e0 !important;
        border-radius: 12px !important;
        color: #1e1e1e !important;
        font-weight: 600 !important;
        padding: 1rem !important;
    }
    
    .streamlit-expanderHeader:hover {
        background-color: #fafafa !important;
        border-color: #ff4444 !important;
    }
    
    .streamlit-expanderContent {
        background-color: white !important;
        border: 2px solid #e0e0e0 !important;
        border-top: none !important;
        border-radius: 0 0 12px 12px !important;
        padding: 1.5rem !important;
    }
    
    /* Expander text */
    .streamlit-expanderContent p,
    .streamlit-expanderContent li {
        color: #1e1e1e !important;
    }
    
    .streamlit-expanderContent strong {
        color: #ff4444 !important;
        font-weight: 700 !important;
    }
    
    .streamlit-expanderContent code {
        background-color: #f5f5f5 !important;
        color: #ff4444 !important;
        padding: 3px 8px !important;
        border-radius: 6px !important;
        font-weight: 600 !important;
        font-family: monospace !important;
    }
    
    /* Regular text */
    .main p {
        color: #333333 !important;
        font-size: 16px !important;
    }
    
    /* Spinner */
    .stSpinner > div {
        border-color: #ff4444 transparent transparent transparent !important;
    }
    
    /* Container styling */
    div[data-testid="column"] {
        background-color: transparent !important;
    }
    
    /* Remove Streamlit branding */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    
    /* Gym icon animation */
    @keyframes float {
        0%, 100% { transform: translateY(0px); }
        50% { transform: translateY(-10px); }
    }
    
    .gym-icon {
        font-size: 4rem;
        text-align: center;
        animation: float 3s ease-in-out infinite;
        margin-bottom: 1rem;
    }
    </style>
    """, unsafe_allow_html=True)
    
    # Center the login form
    col1, col2, col3 = st.columns([1, 2, 1])
    
    with col2:
        # Gym icon
        st.markdown('<div class="gym-icon">🏋️</div>', unsafe_allow_html=True)
        
        # Header
        st.title("Gym Management System")
        st.markdown("### Welcome Back!")
        
        st.divider()
        
        # Login form
        with st.form("login_form", clear_on_submit=False):
            email = st.text_input(
                "Email Address",
                placeholder="your@email.com",
                key="login_email"
            )
            
            password = st.text_input(
                "Password",
                type="password",
                placeholder="Enter your password",
                key="login_password"
            )
            
            remember_me = st.checkbox("🔒 Remember me")
            
            submitted = st.form_submit_button("🔐 LOG IN", use_container_width=True, type="primary")
            
            if submitted:
                if not email or not password:
                    st.error("❌ Please enter both email and password")
                else:
                    with st.spinner("🔄 Logging in..."):
                        success, user_data = login(email, password)
                        
                        if success:
                            st.success(f"✅ Welcome back, {user_data['name']}!")
                            st.balloons()
                            st.rerun()
                        else:
                            st.error("❌ Invalid email or password")
        
        st.divider()
        
        # Registration section
        st.markdown("### 🎉 New to Our Gym?")
        st.write("Join our community and start your fitness journey!")
        
        if st.button("📝 CREATE NEW ACCOUNT", use_container_width=True, type="secondary", key="register_btn"):
            st.session_state['show_registration'] = True
            st.rerun()
        
        st.divider()
        
        # Demo credentials
        with st.expander("📋 Demo Credentials"):
            st.markdown("""
            **👤 Customer Login:**
            - Email: `member1@email.com`
            - Password: `Member123!`
            
            **👨‍🏋️ Trainer Login:**
            - Email: `trainer1@gym.com`
            - Password: `Trainer123!`
            
            **🔑 Admin Login:**
            - Email: `admin@gym.com`
            - Password: `Admin123!`
            """)