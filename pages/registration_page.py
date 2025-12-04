"""
Registration Page
Customer and Trainer registration with clean, professional gym design.
"""

import streamlit as st
from datetime import date
import re

from features.member.operations import MemberOperations
from features.trainer.operations import TrainerOperations
from core.utils import validate_email, validate_phone


def show():
    """Display registration page."""
    
    # Clean Professional Gym CSS
    st.markdown("""
    <style>
    /* Clean white background */
    .stApp {
        background-color: #f5f5f5;
    }
    
    /* Header styling */
    .gym-header {
        background: linear-gradient(135deg, #1e1e1e 0%, #434343 100%);
        padding: 3rem 2rem;
        border-radius: 20px;
        text-align: center;
        margin-bottom: 2rem;
        box-shadow: 0 10px 30px rgba(0, 0, 0, 0.3);
    }
    
    .gym-header h1 {
        color: #ffffff;
        font-size: 3.5rem;
        font-weight: 900;
        margin: 0;
        text-transform: uppercase;
        letter-spacing: 3px;
    }
    
    .gym-header p {
        color: #ff4444;
        font-size: 1.3rem;
        font-weight: 600;
        margin-top: 0.5rem;
    }
    
    /* Tab styling */
    .stTabs [data-baseweb="tab-list"] {
        gap: 1rem;
        background-color: white;
        padding: 1rem;
        border-radius: 15px;
        box-shadow: 0 2px 10px rgba(0, 0, 0, 0.1);
    }
    
    .stTabs [data-baseweb="tab"] {
        height: 60px;
        background-color: #f5f5f5;
        border-radius: 10px;
        padding: 0 2rem;
        font-weight: 600;
        color: #333;
        border: 2px solid transparent;
    }
    
    .stTabs [aria-selected="true"] {
        background-color: #ff4444;
        color: white;
        border-color: #ff4444;
    }
    
    /* Form container */
    .stForm {
        background: white;
        padding: 2.5rem;
        border-radius: 20px;
        box-shadow: 0 5px 20px rgba(0, 0, 0, 0.1);
        border: 1px solid #e0e0e0;
    }
    
    /* Section headers */
    .stForm h4 {
        color: #1e1e1e;
        font-size: 1.4rem;
        font-weight: 700;
        margin-top: 1.5rem;
        margin-bottom: 1rem;
        padding-left: 1rem;
        border-left: 4px solid #ff4444;
    }
    
    /* Input fields */
    .stTextInput > div > div > input,
    .stTextArea > div > div > textarea,
    .stSelectbox > div > div > select,
    .stDateInput > div > div > input,
    .stNumberInput > div > div > input {
        border: 2px solid #e0e0e0;
        border-radius: 10px;
        padding: 12px 16px;
        font-size: 16px;
        color: #333;
        background-color: #fafafa;
        transition: all 0.3s ease;
    }
    
    .stTextInput > div > div > input:focus,
    .stTextArea > div > div > textarea:focus,
    .stSelectbox > div > div > select:focus {
        border-color: #ff4444;
        background-color: white;
        box-shadow: 0 0 0 3px rgba(255, 68, 68, 0.1);
    }
    
    /* Labels */
    .stTextInput label,
    .stTextArea label,
    .stSelectbox label,
    .stDateInput label,
    .stNumberInput label {
        color: #333;
        font-weight: 600;
        font-size: 14px;
    }
    
    /* Radio buttons for membership */
    .stRadio > div {
        background: #fafafa;
        padding: 1.5rem;
        border-radius: 15px;
        border: 2px solid #e0e0e0;
    }
    
    .stRadio label {
        color: #333;
        font-weight: 600;
        font-size: 16px;
    }
    
    /* Submit buttons */
    .stFormSubmitButton > button {
        background: linear-gradient(135deg, #ff4444 0%, #cc0000 100%);
        color: white;
        font-size: 18px;
        font-weight: 700;
        padding: 16px 40px;
        border-radius: 12px;
        border: none;
        box-shadow: 0 5px 15px rgba(255, 68, 68, 0.3);
        transition: all 0.3s ease;
        text-transform: uppercase;
        letter-spacing: 1.5px;
    }
    
    .stFormSubmitButton > button:hover {
        background: linear-gradient(135deg, #cc0000 0%, #990000 100%);
        transform: translateY(-2px);
        box-shadow: 0 8px 20px rgba(255, 68, 68, 0.4);
    }
    
    /* Regular buttons */
    .stButton > button {
        background-color: white;
        color: #1e1e1e;
        font-weight: 600;
        border: 2px solid #1e1e1e;
        border-radius: 10px;
        padding: 10px 30px;
        transition: all 0.3s ease;
    }
    
    .stButton > button:hover {
        background-color: #1e1e1e;
        color: white;
        transform: translateY(-2px);
    }
    
    /* Success boxes */
    .stSuccess {
        background-color: #d4edda;
        color: #155724;
        border: 2px solid #c3e6cb;
        border-radius: 10px;
        padding: 1rem;
        font-weight: 600;
    }
    
    /* Info boxes */
    .stInfo {
        background-color: #d1ecf1;
        color: #0c5460;
        border: 2px solid #bee5eb;
        border-radius: 10px;
        padding: 1rem;
        font-weight: 500;
    }
    
    /* Error boxes */
    .stError {
        background-color: #f8d7da;
        color: #721c24;
        border: 2px solid #f5c6cb;
        border-radius: 10px;
        padding: 1rem;
        font-weight: 600;
    }
    
    /* Warning boxes */
    .stWarning {
        background-color: #fff3cd;
        color: #856404;
        border: 2px solid #ffeaa7;
        border-radius: 10px;
        padding: 1rem;
        font-weight: 500;
    }
    
    /* Checkbox */
    .stCheckbox {
        font-size: 16px;
        font-weight: 500;
        color: #333;
    }
    
    /* Expander */
    .streamlit-expanderHeader {
        background-color: #fafafa;
        border: 2px solid #e0e0e0;
        border-radius: 10px;
        font-weight: 600;
        color: #333;
    }
    
    /* Divider */
    hr {
        margin: 2rem 0;
        border: 0;
        border-top: 2px solid #e0e0e0;
    }
    
    /* Success screen styling */
    .success-container {
        background: white;
        padding: 3rem;
        border-radius: 20px;
        box-shadow: 0 10px 40px rgba(0, 0, 0, 0.1);
        text-align: center;
        margin: 2rem auto;
        max-width: 800px;
    }
    
    .success-icon {
        font-size: 5rem;
        margin-bottom: 1rem;
    }
    
    .success-title {
        color: #1e1e1e;
        font-size: 3rem;
        font-weight: 900;
        margin-bottom: 1rem;
    }
    
    .success-subtitle {
        color: #ff4444;
        font-size: 1.5rem;
        font-weight: 600;
        margin-bottom: 2rem;
    }
    
    /* Membership plan styling */
    .membership-option {
        background: white;
        padding: 1rem;
        border: 2px solid #e0e0e0;
        border-radius: 10px;
        margin: 0.5rem 0;
        transition: all 0.3s ease;
    }
    
    .membership-option:hover {
        border-color: #ff4444;
        background-color: #fff5f5;
    }
    </style>
    """, unsafe_allow_html=True)
    
    # Check if registration was successful
    if st.session_state.get('registration_success', False):
        show_success_screen()
        return
    
    # Header
    st.markdown("""
    <div class="gym-header">
        <h1>🏋️ GYM REGISTRATION</h1>
        <p>Start Your Fitness Journey Today</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Tabs
    tab1, tab2 = st.tabs(["👤 MEMBER REGISTRATION", "👨‍🏋️ TRAINER APPLICATION"])
    
    with tab1:
        show_member_registration()
    
    with tab2:
        show_trainer_registration()
    
    # Back to login
    st.divider()
    col1, col2, col3 = st.columns([1, 1, 1])
    with col2:
        if st.button("← BACK TO LOGIN", key="back_to_login", use_container_width=True):
            st.session_state['show_registration'] = False
            st.rerun()


def show_success_screen():
    """Display success screen after registration."""
    success_type = st.session_state.get('registration_type', 'member')
    user_name = st.session_state.get('registration_name', 'User')
    user_id = st.session_state.get('registration_id', 'N/A')
    
    st.balloons()
    
    st.markdown("""
    <div class="success-container">
        <div class="success-icon">🎉</div>
        <h1 class="success-title">SUCCESS!</h1>
    </div>
    """, unsafe_allow_html=True)
    
    if success_type == 'member':
        st.success(f"### Welcome to our gym, {user_name}! 🏋️")
        
        col1, col2 = st.columns(2)
        with col1:
            st.info(f"**👤 Member ID:** {user_id}")
        with col2:
            st.info(f"**📧 Email:** Confirmed")
        
        st.markdown("---")
        st.markdown("### ✅ Your Account is Ready!")
        
        col_a, col_b = st.columns(2)
        with col_a:
            st.markdown("""
            **What's Included:**
            - ✓ Full gym access
            - ✓ Session booking system
            - ✓ Progress tracking
            - ✓ Personal workout plans
            """)
        
        with col_b:
            st.markdown("""
            **Next Steps:**
            1. Log in to your account
            2. Complete your profile
            3. Book your first session
            4. Start training!
            """)
    
    else:  # trainer
        st.success(f"### Application Submitted, {user_name}! 👨‍🏋️")
        
        col1, col2 = st.columns(2)
        with col1:
            st.info(f"**📋 Application ID:** {user_id}")
        with col2:
            st.info(f"**⏱️ Review Time:** 3-5 Days")
        
        st.markdown("---")
        st.markdown("### 📋 What Happens Next:")
        
        st.markdown("""
        1. **Application Review** - Our HR team reviews your qualifications
        2. **Phone Screening** - Initial interview (15-30 minutes)
        3. **In-Person Interview** - Visit our facility and meet the team
        4. **Onboarding** - Welcome aboard and start training members!
        
        ℹ️ We'll contact you at the email address you provided within 3-5 business days.
        """)
    
    st.divider()
    
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        if st.button("🔐 GO TO LOGIN", type="primary", use_container_width=True):
            st.session_state.pop('registration_success', None)
            st.session_state.pop('registration_type', None)
            st.session_state.pop('registration_name', None)
            st.session_state.pop('registration_id', None)
            st.session_state.pop('show_registration', None)
            st.rerun()


def show_member_registration():
    """Member registration form."""
    
    st.markdown("### 🏃 Become a Member")
    st.write("Join our community and achieve your fitness goals")
    
    with st.form("member_registration"):
        # Account info
        st.markdown("#### 📧 Account Information")
        email = st.text_input("Email Address *", placeholder="your.email@example.com")
        
        col1, col2 = st.columns(2)
        with col1:
            password = st.text_input("Password *", type="password", placeholder="Minimum 8 characters")
        with col2:
            confirm_password = st.text_input("Confirm Password *", type="password", placeholder="Re-enter password")
        
        st.divider()
        
        # Personal info
        st.markdown("#### 👤 Personal Information")
        col3, col4 = st.columns(2)
        with col3:
            first_name = st.text_input("First Name *", placeholder="John")
        with col4:
            last_name = st.text_input("Last Name *", placeholder="Doe")
        
        col5, col6 = st.columns(2)
        with col5:
            phone = st.text_input("Phone Number *", placeholder="5551234567")
        with col6:
            date_of_birth = st.date_input(
                "Date of Birth *",
                min_value=date(1920, 1, 1),
                max_value=date.today(),
                value=date(1990, 1, 1)
            )
        
        st.divider()
        
        # Membership
        st.markdown("#### 💳 Choose Your Membership Plan")
        
        membership_type = st.radio(
            "Select Your Plan:",
            [
                "Basic - $29/month - Gym Access + Equipment + Locker Room",
                "Premium - $49/month - All Basic + Group Classes + Sauna + 1 PT Session/month",
                "VIP - $99/month - All Premium + Unlimited PT + Nutrition Consulting + Priority"
            ],
            help="All memberships include 24/7 gym access"
        )
        
        # Emergency contact
        with st.expander("🆘 Emergency Contact (Optional but Recommended)"):
            st.info("Provide an emergency contact for safety purposes")
            col7, col8 = st.columns(2)
            with col7:
                emergency_name = st.text_input("Contact Name", placeholder="Emergency contact person")
            with col8:
                emergency_phone = st.text_input("Contact Phone", placeholder="5559876543")
        
        # Terms
        st.divider()
        terms = st.checkbox("✅ I agree to the Terms & Conditions and Privacy Policy *")
        
        # Submit
        submitted = st.form_submit_button("🎯 COMPLETE REGISTRATION", type="primary", use_container_width=True)
        
        if submitted:
            errors = []
            
            # Validate
            is_valid, msg = validate_email(email)
            if not is_valid:
                errors.append(f"❌ {msg}")
            
            if len(password) < 8:
                errors.append("❌ Password must be at least 8 characters")
            if password != confirm_password:
                errors.append("❌ Passwords do not match")
            
            if not first_name or not last_name:
                errors.append("❌ First and Last name are required")
            
            is_valid, phone_result = validate_phone(phone)
            if not is_valid:
                errors.append(f"❌ {phone_result}")
            else:
                phone = phone_result
            
            age = (date.today() - date_of_birth).days // 365
            if age < 18:
                errors.append("❌ You must be 18 or older to register")
            
            if not terms:
                errors.append("❌ You must agree to Terms & Conditions")
            
            if errors:
                for error in errors:
                    st.error(error)
            else:
                try:
                    # Extract membership type
                    membership = membership_type.split(" - ")[0].lower()
                    
                    # Clean emergency phone if provided
                    clean_emergency_phone = None
                    if emergency_phone:
                        is_valid, result = validate_phone(emergency_phone)
                        if is_valid:
                            clean_emergency_phone = result
                    
                    # Create member
                    member_ops = MemberOperations()
                    result = member_ops.create_member(
                        email=email,
                        password=password,
                        first_name=first_name,
                        last_name=last_name,
                        phone=phone,
                        date_of_birth=str(date_of_birth),
                        membership_type=membership,
                        emergency_contact_name=emergency_name if emergency_name else None,
                        emergency_contact_phone=clean_emergency_phone
                    )
                    
                    # Set success flags
                    st.session_state['registration_success'] = True
                    st.session_state['registration_type'] = 'member'
                    st.session_state['registration_name'] = first_name
                    st.session_state['registration_id'] = result['member_id']
                    st.rerun()
                
                except Exception as e:
                    st.error(f"❌ Registration failed: {str(e)}")


def show_trainer_registration():
    """Trainer registration form."""
    
    st.markdown("### 💪 Join Our Trainer Team")
    st.write("Help members achieve their fitness goals as a professional trainer")
    
    with st.form("trainer_registration"):
        # Account
        st.markdown("#### 📧 Account Information")
        email = st.text_input("Email Address *", placeholder="trainer.email@example.com")
        
        col1, col2 = st.columns(2)
        with col1:
            password = st.text_input("Password *", type="password", placeholder="Minimum 8 characters")
        with col2:
            confirm_password = st.text_input("Confirm Password *", type="password", placeholder="Re-enter password")
        
        st.divider()
        
        # Personal
        st.markdown("#### 👤 Personal Information")
        col3, col4 = st.columns(2)
        with col3:
            first_name = st.text_input("First Name *", placeholder="John")
        with col4:
            last_name = st.text_input("Last Name *", placeholder="Smith")
        
        phone = st.text_input("Phone Number *", placeholder="5551234567")
        
        st.divider()
        
        # Professional
        st.markdown("#### 🎓 Professional Credentials")
        
        qualification = st.text_area(
            "Qualifications & Certifications *",
            height=120,
            placeholder="List your certifications, degrees, and qualifications...\n\nExamples:\n- NASM Certified Personal Trainer (CPT)\n- ACE Personal Trainer Certification\n- Bachelor's in Exercise Science\n- Sports Nutrition Specialist"
        )
        
        col5, col6 = st.columns(2)
        with col5:
            specialization = st.selectbox(
                "Primary Specialization *",
                [
                    "Strength Training",
                    "Weight Loss",
                    "Yoga & Flexibility",
                    "CrossFit",
                    "Bodybuilding",
                    "Sports Performance",
                    "Rehabilitation",
                    "Senior Fitness",
                    "Nutrition Coaching",
                    "Other"
                ]
            )
        
        with col6:
            salary_expectation = st.number_input(
                "Annual Salary Expectation ($) *",
                min_value=20000,
                max_value=200000,
                value=50000,
                step=5000,
                help="Base salary (excludes bonuses)"
            )
        
        experience = st.slider(
            "Years of Professional Experience *",
            min_value=0,
            max_value=30,
            value=2,
            help="Total years as a certified trainer"
        )
        
        # Additional info
        with st.expander("📝 Additional Information (Optional)"):
            st.info("Tell us more about your training philosophy and achievements")
            about = st.text_area(
                "About You",
                placeholder="Your training philosophy, notable achievements, specialties, client success stories...",
                height=100
            )
        
        # Agreement
        st.divider()
        terms = st.checkbox("✅ I agree to the Trainer Terms & Conditions and Code of Conduct *")
        
        # Submit
        submitted = st.form_submit_button("🚀 SUBMIT APPLICATION", type="primary", use_container_width=True)
        
        if submitted:
            errors = []
            
            # Validate
            is_valid, msg = validate_email(email)
            if not is_valid:
                errors.append(f"❌ {msg}")
            
            if len(password) < 8:
                errors.append("❌ Password must be at least 8 characters")
            if password != confirm_password:
                errors.append("❌ Passwords do not match")
            
            if not first_name or not last_name:
                errors.append("❌ First and Last name are required")
            
            is_valid, phone_result = validate_phone(phone)
            if not is_valid:
                errors.append(f"❌ {phone_result}")
            else:
                phone = phone_result
            
            if len(qualification) < 10:
                errors.append("❌ Please provide detailed qualifications (minimum 10 characters)")
            
            if not terms:
                errors.append("❌ You must agree to Trainer Terms & Conditions")
            
            if errors:
                for error in errors:
                    st.error(error)
            else:
                try:
                    # Create trainer
                    trainer_ops = TrainerOperations()
                    result = trainer_ops.create_trainer(
                        email=email,
                        password=password,
                        first_name=first_name,
                        last_name=last_name,
                        phone=phone,
                        qualification=qualification,
                        specialization=specialization,
                        salary=float(salary_expectation)
                    )
                    
                    # Set success flags
                    st.session_state['registration_success'] = True
                    st.session_state['registration_type'] = 'trainer'
                    st.session_state['registration_name'] = first_name
                    st.session_state['registration_id'] = result['trainer_id']
                    st.rerun()
                
                except Exception as e:
                    st.error(f"❌ Application failed: {str(e)}")