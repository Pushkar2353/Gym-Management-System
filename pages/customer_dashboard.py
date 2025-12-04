"""
Customer Dashboard
Main dashboard for gym members with proper navigation and subscription management.
"""

import streamlit as st
from datetime import date, datetime, timedelta
from core.auth import get_member_id, get_user_id
from shared.components import show_header, show_sidebar, show_stats_row
from features.progress.operations import ProgressOperations
from features.workout_log.operations import WorkoutLogOperations
from features.booking.operations import BookingOperations
from features.notification.operations import NotificationOperations
from features.session.operations import SessionOperations
from features.exercise.operations import ExerciseOperations
from features.payment.operations import PaymentOperations
from features.member.operations import MemberOperations
from core.config import config
from core.utils import validate_phone


def show():
    """Display customer dashboard."""
    
    # Initialize navigation state
    if 'customer_page' not in st.session_state:
        st.session_state['customer_page'] = 'overview'
    
    # Sidebar with navigation
    show_customer_sidebar()
    
    # Get member ID
    member_id = get_member_id()
    user_id = get_user_id()
    
    if not member_id:
        st.error("Member information not found")
        return
    
    # Route to appropriate page
    page = st.session_state['customer_page']
    
    if page == 'overview':
        show_overview(member_id)
    elif page == 'personal_info':
        show_personal_info(member_id)
    elif page == 'log_workout':
        show_log_workout(member_id)
    elif page == 'book_session':
        show_book_session(member_id)
    elif page == 'my_bookings':
        show_my_bookings(member_id)
    elif page == 'subscription':
        show_subscription(member_id, user_id)
    elif page == 'progress':
        show_progress(member_id)
    elif page == 'notifications':
        show_notifications(user_id)


def show_customer_sidebar():
    """Display customer sidebar with navigation and notification badge."""
    with st.sidebar:
        st.markdown(f"### 👤 {st.session_state.get('name', 'User')}")
        st.markdown(f"**Email:** {st.session_state.get('email', 'N/A')}")
        
        st.divider()
        
        # Get unread notification count
        try:
            user_id = get_user_id()
            notif_ops = NotificationOperations()
            unread_count = notif_ops.get_unread_count(user_id)
        except:
            unread_count = 0
        
        # Custom CSS for notification badge
        if unread_count > 0:
            st.markdown("""
            <style>
            .notification-badge {
                background-color: #FF4B4B;
                color: white;
                border-radius: 10px;
                padding: 2px 8px;
                font-size: 12px;
                font-weight: bold;
                margin-left: 5px;
            }
            </style>
            """, unsafe_allow_html=True)
        
        # Navigation menu
        st.markdown("### 📌 Navigation")
        
        if st.button("📊 Dashboard", use_container_width=True, 
                    type="primary" if st.session_state['customer_page'] == 'overview' else "secondary"):
            st.session_state['customer_page'] = 'overview'
            st.rerun()
        
        if st.button("👤 Personal Info", use_container_width=True,
                   type="primary" if st.session_state['customer_page'] == 'personal_info' else "secondary"):
            st.session_state['customer_page'] = 'personal_info'
            st.rerun()
        
        if st.button("💪 Log Workout", use_container_width=True,
                    type="primary" if st.session_state['customer_page'] == 'log_workout' else "secondary"):
            st.session_state['customer_page'] = 'log_workout'
            st.rerun()
        
        if st.button("📅 Book Session", use_container_width=True,
                    type="primary" if st.session_state['customer_page'] == 'book_session' else "secondary"):
            st.session_state['customer_page'] = 'book_session'
            st.rerun()
        
        if st.button("🎫 My Bookings", use_container_width=True,
                    type="primary" if st.session_state['customer_page'] == 'my_bookings' else "secondary"):
            st.session_state['customer_page'] = 'my_bookings'
            st.rerun()
        
        if st.button("💳 Subscription", use_container_width=True,
                    type="primary" if st.session_state['customer_page'] == 'subscription' else "secondary"):
            st.session_state['customer_page'] = 'subscription'
            st.rerun()
        
        if st.button("📈 Progress", use_container_width=True,
                    type="primary" if st.session_state['customer_page'] == 'progress' else "secondary"):
            st.session_state['customer_page'] = 'progress'
            st.rerun()
        
        # Notifications button with styled badge
        if unread_count > 0:
            # Show count in red badge
            notification_label = f"🔔 Notifications **({unread_count})**"
        else:
            notification_label = "🔔 Notifications"
        
        if st.button(notification_label, use_container_width=True,
                    type="primary" if st.session_state['customer_page'] == 'notifications' else "secondary"):
            st.session_state['customer_page'] = 'notifications'
            st.rerun()
        
        # Show unread indicator below button
        if unread_count > 0:
            st.caption(f"📬 You have {unread_count} unread notification{'s' if unread_count != 1 else ''}")
        
        st.divider()
        
        # Logout button
        from core.auth import logout
        if st.button("🚪 Logout", use_container_width=True, type="secondary"):
            logout()
            st.rerun()

def show_personal_info(member_id):
    """Display and edit personal information - FIXED VERSION."""
    
    # Custom CSS for professional styling
    st.markdown("""
    <style>
    .profile-banner {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 2.5rem 2rem;
        border-radius: 12px;
        color: white;
        margin-bottom: 2rem;
    }
    .info-section {
        background: white;
        padding: 1.5rem;
        border-radius: 8px;
        border: 1px solid #e0e0e0;
        margin-bottom: 1rem;
    }
    .info-label {
        color: #666;
        font-size: 0.9rem;
        font-weight: 500;
        margin-bottom: 0.3rem;
    }
    .info-value {
        color: #222;
        font-size: 1.1rem;
        font-weight: 400;
    }
    .edit-section {
        background: #f8f9fa;
        padding: 1.5rem;
        border-radius: 8px;
        border: 2px dashed #667eea;
    }
    </style>
    """, unsafe_allow_html=True)
    
    show_header("👤 My Profile", "Manage your personal information")
    
    try:
        # Get member details directly from database
        from core.database import get_db_connection
        
        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)
        
        # Query to get all member details including calculated fields
        query = """
        SELECT 
            m.member_id,
            m.user_id,
            m.first_name,
            m.last_name,
            CONCAT(m.first_name, ' ', m.last_name) AS full_name,
            u.email,
            m.phone,
            m.date_of_birth,
            TIMESTAMPDIFF(YEAR, m.date_of_birth, CURDATE()) AS age,
            m.membership_type,
            m.join_date,
            DATEDIFF(CURDATE(), m.join_date) AS days_as_member,
            m.status,
            m.emergency_contact_name,
            m.emergency_contact_phone
        FROM member m
        JOIN user u ON m.user_id = u.user_id
        WHERE m.member_id = %s
        """
        
        cursor.execute(query, (member_id,))
        member = cursor.fetchone()
        
        cursor.close()
        connection.close()
        
        if not member:
            st.error("Member information not found")
            return
        
        # Check if update was successful
        if st.session_state.get('profile_updated', False):
            st.success("✅ Your profile has been updated successfully!")
            st.balloons()
            st.session_state['profile_updated'] = False
        
        # Profile Banner
        st.markdown(f"""
        <div class="profile-banner">
            <h1 style='margin: 0; font-size: 2rem;'>👋 Hello, {member['first_name']}!</h1>
            <p style='margin: 0.5rem 0 0 0; font-size: 1.1rem; opacity: 0.9;'>{member['membership_type'].upper()} Member</p>
        </div>
        """, unsafe_allow_html=True)
        
        # Two columns layout
        col1, col2 = st.columns([1.2, 1])
        
        with col1:
            st.markdown("### 📋 Your Information")
            
            # Personal Information Card
            st.markdown("<div class='info-section'>", unsafe_allow_html=True)
            st.markdown("**Personal Details**")
            
            col_a, col_b = st.columns(2)
            with col_a:
                st.markdown(f"""
                <div style='margin: 1rem 0;'>
                    <div class='info-label'>Full Name</div>
                    <div class='info-value'>{member['full_name']}</div>
                </div>
                """, unsafe_allow_html=True)
            
            with col_b:
                st.markdown(f"""
                <div style='margin: 1rem 0;'>
                    <div class='info-label'>Date of Birth</div>
                    <div class='info-value'>{member['date_of_birth']} ({member['age']} years old)</div>
                </div>
                """, unsafe_allow_html=True)
            
            st.markdown("</div>", unsafe_allow_html=True)
            
            # Contact Information Card
            st.markdown("<div class='info-section'>", unsafe_allow_html=True)
            st.markdown("**Contact Information**")
            
            st.markdown(f"""
            <div style='margin: 1rem 0;'>
                <div class='info-label'>Email Address</div>
                <div class='info-value'>{member['email']}</div>
            </div>
            """, unsafe_allow_html=True)
            
            st.markdown(f"""
            <div style='margin: 1rem 0;'>
                <div class='info-label'>Phone Number</div>
                <div class='info-value'>{member['phone']}</div>
            </div>
            """, unsafe_allow_html=True)
            
            st.markdown("</div>", unsafe_allow_html=True)
            
            # Emergency Contact Card
            st.markdown("<div class='info-section'>", unsafe_allow_html=True)
            st.markdown("**Emergency Contact**")
            
            if member['emergency_contact_name']:
                col_c, col_d = st.columns(2)
                with col_c:
                    st.markdown(f"""
                    <div style='margin: 1rem 0;'>
                        <div class='info-label'>Contact Name</div>
                        <div class='info-value'>{member['emergency_contact_name']}</div>
                    </div>
                    """, unsafe_allow_html=True)
                
                with col_d:
                    st.markdown(f"""
                    <div style='margin: 1rem 0;'>
                        <div class='info-label'>Contact Phone</div>
                        <div class='info-value'>{member['emergency_contact_phone'] if member['emergency_contact_phone'] else 'Not provided'}</div>
                    </div>
                    """, unsafe_allow_html=True)
            else:
                st.info("No emergency contact added yet")
            
            st.markdown("</div>", unsafe_allow_html=True)
            
            # Membership Information Card
            st.markdown("<div class='info-section'>", unsafe_allow_html=True)
            st.markdown("**Membership Information**")
            
            col_e, col_f = st.columns(2)
            with col_e:
                st.markdown(f"""
                <div style='margin: 1rem 0;'>
                    <div class='info-label'>Membership Type</div>
                    <div class='info-value'>{member['membership_type'].upper()}</div>
                </div>
                """, unsafe_allow_html=True)
            
            with col_f:
                st.markdown(f"""
                <div style='margin: 1rem 0;'>
                    <div class='info-label'>Member Since</div>
                    <div class='info-value'>{member['join_date']}</div>
                </div>
                """, unsafe_allow_html=True)
            
            # Calculate membership duration
            days = member['days_as_member']
            years = days // 365
            months = (days % 365) // 30
            
            if years > 0:
                duration_text = f"{years} year{'s' if years != 1 else ''}, {months} month{'s' if months != 1 else ''}"
            elif months > 0:
                duration_text = f"{months} month{'s' if months != 1 else ''}"
            else:
                duration_text = f"{days} day{'s' if days != 1 else ''}"
            
            st.markdown(f"""
            <div style='margin: 1rem 0;'>
                <div class='info-label'>Membership Duration</div>
                <div class='info-value'>{duration_text}</div>
            </div>
            """, unsafe_allow_html=True)
            
            st.markdown("</div>", unsafe_allow_html=True)
        
        with col2:
            st.markdown("### ✏️ Edit Profile")
            
            st.markdown("<div class='edit-section'>", unsafe_allow_html=True)
            
            st.info("💡 Update any information below and click Save Changes")
            
            # Edit form
            with st.form("edit_profile_form", clear_on_submit=False):
                
                # Name fields
                st.markdown("**Name**")
                col_a, col_b = st.columns(2)
                with col_a:
                    first_name = st.text_input(
                        "First Name",
                        value=member['first_name'],
                        label_visibility="collapsed",
                        placeholder="First name"
                    )
                with col_b:
                    last_name = st.text_input(
                        "Last Name",
                        value=member['last_name'],
                        label_visibility="collapsed",
                        placeholder="Last name"
                    )
                
                st.markdown("<br>", unsafe_allow_html=True)
                
                # Phone
                st.markdown("**Phone Number**")
                phone = st.text_input(
                    "Phone",
                    value=member['phone'],
                    label_visibility="collapsed",
                    placeholder="10-digit phone number"
                )
                
                st.markdown("<br>", unsafe_allow_html=True)
                
                # Date of Birth
                st.markdown("**Date of Birth**")
                current_dob = member['date_of_birth']
                if isinstance(current_dob, str):
                    current_dob = datetime.strptime(current_dob, "%Y-%m-%d").date()
                elif isinstance(current_dob, datetime):
                    current_dob = current_dob.date()
                
                date_of_birth = st.date_input(
                    "DOB",
                    value=current_dob,
                    min_value=date(1920, 1, 1),
                    max_value=date.today(),
                    label_visibility="collapsed"
                )
                
                st.markdown("<br>", unsafe_allow_html=True)
                
                # Emergency Contact
                st.markdown("**Emergency Contact (Optional)**")
                emergency_name = st.text_input(
                    "Emergency Name",
                    value=member['emergency_contact_name'] if member['emergency_contact_name'] else "",
                    label_visibility="collapsed",
                    placeholder="Contact person name"
                )
                
                emergency_phone = st.text_input(
                    "Emergency Phone",
                    value=member['emergency_contact_phone'] if member['emergency_contact_phone'] else "",
                    label_visibility="collapsed",
                    placeholder="Contact phone number"
                )
                
                st.markdown("<br>", unsafe_allow_html=True)
                
                # Submit button
                submit = st.form_submit_button(
                    "💾 Save Changes",
                    type="primary",
                    use_container_width=True
                )
                
                if submit:
                    errors = []
                    
                    # Validate
                    if not first_name or len(first_name) < 2:
                        errors.append("First name must be at least 2 characters")
                    
                    if not last_name or len(last_name) < 2:
                        errors.append("Last name must be at least 2 characters")
                    
                    # Validate phone
                    is_valid, phone_result = validate_phone(phone)
                    if not is_valid:
                        errors.append(phone_result)
                    else:
                        phone = phone_result
                    
                    # Validate emergency phone if provided
                    if emergency_phone:
                        is_valid, emergency_result = validate_phone(emergency_phone)
                        if not is_valid:
                            errors.append(f"Emergency {emergency_result}")
                        else:
                            emergency_phone = emergency_result
                    
                    # Validate age
                    age = (date.today() - date_of_birth).days // 365
                    if age < 18:
                        errors.append("You must be at least 18 years old")
                    
                    if errors:
                        for error in errors:
                            st.error(error)
                    else:
                        try:
                            # Update database
                            connection = get_db_connection()
                            cursor = connection.cursor()
                            
                            # Update member table
                            update_query = """
                            UPDATE member 
                            SET first_name = %s, 
                                last_name = %s, 
                                phone = %s,
                                date_of_birth = %s,
                                emergency_contact_name = %s,
                                emergency_contact_phone = %s
                            WHERE member_id = %s
                            """
                            
                            cursor.execute(update_query, (
                                first_name, 
                                last_name, 
                                phone,
                                date_of_birth,
                                emergency_name if emergency_name else None,
                                emergency_phone if emergency_phone else None,
                                member_id
                            ))
                            
                            connection.commit()
                            
                            cursor.close()
                            connection.close()
                            
                            # Update session state name
                            st.session_state['name'] = f"{first_name} {last_name}"
                            
                            # Create notification
                            notif_ops = NotificationOperations()
                            notif_ops.create_notification(
                                user_id=get_user_id(),
                                title='✅ Profile Updated',
                                message='Your personal information has been successfully updated.',
                                notification_type='system'
                            )
                            
                            # Set success flag
                            st.session_state['profile_updated'] = True
                            st.rerun()
                        
                        except Exception as e:
                            st.error(f"Failed to update profile: {str(e)}")
            
            st.markdown("</div>", unsafe_allow_html=True)
            
            # Cancel button outside form
            if st.button("← Back to Dashboard", use_container_width=True):
                st.session_state['customer_page'] = 'overview'
                st.rerun()
        
        # Help section at bottom
        st.divider()
        with st.expander("❓ Frequently Asked Questions"):
            st.markdown("""
            **Can I change my email address?**  
            For security reasons, email changes must be done by contacting gym administration.
            
            **Can I change my membership type here?**  
            No, use the Subscription page to upgrade or downgrade your membership.
            
            **What if I enter wrong information?**  
            You can edit and update your information anytime by returning to this page.
            
            **Is my information secure?**  
            Yes, all your personal information is encrypted and securely stored.
            
            **Who can see my information?**  
            Only you and authorized gym staff can access your profile information.
            """)
    
    except Exception as e:
        st.error(f"Error loading profile: {str(e)}")
        import traceback
        st.error(traceback.format_exc())
        
def show_overview(member_id):
    """Display overview section."""
    show_header("📊 Dashboard", "Welcome to your fitness journey!")
    
    try:
        # Get progress summary
        progress_ops = ProgressOperations()
        progress = progress_ops.get_progress_summary(member_id)
        
        workout_ops = WorkoutLogOperations()
        todays_workouts = workout_ops.get_todays_workouts(member_id)
        
        booking_ops = BookingOperations()
        upcoming = booking_ops.get_upcoming_bookings(member_id)
        
        # Stats
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric(
                "Total Workouts",
                progress['total_workouts'] if progress else 0
            )
        
        with col2:
            st.metric(
                "Current Streak",
                f"{progress['current_streak_days']} days" if progress else "0 days"
            )
        
        with col3:
            st.metric(
                "Today's Workouts",
                len(todays_workouts) if todays_workouts else 0
            )
        
        with col4:
            st.metric(
                "Upcoming Sessions",
                len(upcoming) if upcoming else 0
            )
        
        st.divider()
        
        # Quick actions
        st.subheader("⚡ Quick Actions")
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            if st.button("💪 Log Workout", use_container_width=True, type="primary", key="qa_workout"):
                st.session_state['customer_page'] = 'log_workout'
                st.rerun()
        
        with col2:
            if st.button("📅 Book Session", use_container_width=True, key="qa_book"):
                st.session_state['customer_page'] = 'book_session'
                st.rerun()
        
        with col3:
            if st.button("💳 Subscription", use_container_width=True, key="qa_subscription"):
                st.session_state['customer_page'] = 'subscription'
                st.rerun()
        
        with col4:
            if st.button("📈 View Progress", use_container_width=True, key="qa_progress"):
                st.session_state['customer_page'] = 'progress'
                st.rerun()
        
        # Recent activity
        st.divider()
        st.subheader("🏋️ Recent Workouts")
        
        if todays_workouts and len(todays_workouts) > 0:
            for workout in todays_workouts:
                with st.container():
                    col1, col2, col3, col4 = st.columns([3, 1, 1, 1])
                    with col1:
                        st.write(f"**{workout['exercise_name']}** ({workout['category']})")
                    with col2:
                        st.write(f"{workout['sets_completed']} sets")
                    with col3:
                        st.write(f"{workout['reps_completed']} reps")
                    with col4:
                        if workout['calories_burned']:
                            st.write(f"{workout['calories_burned']:.0f} cal")
                    st.divider()
        else:
            st.info("No workouts logged today. Start your fitness journey now!")
        
        # Upcoming bookings preview
        st.divider()
        st.subheader("📅 Upcoming Sessions")
        
        if upcoming and len(upcoming) > 0:
            for booking in upcoming[:3]:  # Show only first 3
                with st.container():
                    col1, col2, col3 = st.columns([2, 2, 1])
                    
                    with col1:
                        st.write(f"**{booking['session_type'].replace('_', ' ').title()}**")
                        st.caption(f"Trainer: {booking['trainer_name']}")
                    
                    with col2:
                        st.write(f"📅 {booking['session_date']}")
                        st.write(f"🕒 {booking['start_time']}")
                    
                    with col3:
                        status = booking['status']
                        if status == 'confirmed':
                            st.success("✓ Confirmed")
                    
                    st.divider()
            
            if len(upcoming) > 3:
                if st.button(f"View All {len(upcoming)} Bookings", key="view_all_bookings"):
                    st.session_state['customer_page'] = 'my_bookings'
                    st.rerun()
        else:
            st.info("No upcoming sessions. Book a session to get started!")
        
    except Exception as e:
        st.error(f"Error loading overview: {str(e)}")


def show_log_workout(member_id):
    """Display log workout form."""
    show_header("💪 Log Workout", "Track your exercise session")
    
    try:
        exercise_ops = ExerciseOperations()
        exercises = exercise_ops.get_all_exercises()
        
        if not exercises:
            st.warning("No exercises available")
            return
        
        # Check if workout was just logged
        if st.session_state.get('workout_logged', False):
            st.success("✅ Workout logged successfully!")
            st.balloons()
            
            col1, col2 = st.columns(2)
            with col1:
                if st.button("Log Another Workout", use_container_width=True, type="primary"):
                    st.session_state['workout_logged'] = False
                    st.rerun()
            with col2:
                if st.button("Back to Dashboard", use_container_width=True):
                    st.session_state['workout_logged'] = False
                    st.session_state['customer_page'] = 'overview'
                    st.rerun()
            
            st.stop()
        
        with st.form("log_workout_form", clear_on_submit=True):
            st.subheader("Exercise Details")
            
            # Exercise selection
            exercise_options = {f"{ex['name']} ({ex['category']})": ex['exercise_id'] for ex in exercises}
            selected_exercise = st.selectbox("Select Exercise *", options=list(exercise_options.keys()))
            exercise_id = exercise_options[selected_exercise]
            
            # Workout details
            col1, col2 = st.columns(2)
            with col1:
                sets = st.number_input("Sets *", min_value=1, max_value=20, value=3)
                weight = st.number_input("Weight (lbs)", min_value=0.0, max_value=1000.0, value=0.0, step=5.0)
            
            with col2:
                reps = st.number_input("Reps *", min_value=1, max_value=100, value=10)
                duration = st.number_input("Duration (minutes)", min_value=0, max_value=300, value=0)
            
            notes = st.text_area("Notes (optional)", placeholder="How did this workout feel?")
            
            col1, col2 = st.columns([1, 1])
            
            with col1:
                submitted = st.form_submit_button("✅ Log Workout", type="primary", use_container_width=True)
            
            with col2:
                cancel = st.form_submit_button("Cancel", use_container_width=True)
            
            if cancel:
                st.session_state['customer_page'] = 'overview'
                st.rerun()
            
            if submitted:
                try:
                    workout_ops = WorkoutLogOperations()
                    result = workout_ops.log_workout(
                        member_id=member_id,
                        exercise_id=exercise_id,
                        sets=sets,
                        reps=reps,
                        weight=weight if weight > 0 else None,
                        duration=duration if duration > 0 else None,
                        notes=notes if notes else None
                    )
                    
                    # Set flag and rerun to show success message
                    st.session_state['workout_logged'] = True
                    st.rerun()
                    
                except Exception as e:
                    st.error(f"Error logging workout: {str(e)}")
    
    except Exception as e:
        st.error(f"Error: {str(e)}")


def show_book_session(member_id):
    """Display session booking page with waitlist support."""
    show_header("📅 Book a Session", "Reserve your spot in upcoming training sessions")
    
    if 'booking_session_id' not in st.session_state:
        st.session_state['booking_session_id'] = None
    
    try:
        session_ops = SessionOperations()
        
        # If booking was just completed
        if st.session_state.get('booking_completed', False):
            st.success("🎉 Booking confirmed successfully!")
            st.balloons()
            
            col1, col2 = st.columns(2)
            with col1:
                if st.button("Book Another Session", use_container_width=True, type="primary"):
                    st.session_state['booking_completed'] = False
                    st.session_state['booking_session_id'] = None
                    st.rerun()
            with col2:
                if st.button("View My Bookings", use_container_width=True):
                    st.session_state['booking_completed'] = False
                    st.session_state['booking_session_id'] = None
                    st.session_state['customer_page'] = 'my_bookings'
                    st.rerun()
            
            st.stop()
        
        # If waitlist was just joined
        if st.session_state.get('waitlist_joined', False):
            position = st.session_state.get('waitlist_position', 0)
            st.success(f"✅ You've joined the waitlist!")
            st.info(f"📋 Your position: #{position}")
            st.write("We'll notify you when a spot opens up.")
            
            col1, col2 = st.columns(2)
            with col1:
                if st.button("View My Waitlists", use_container_width=True, type="primary"):
                    st.session_state['waitlist_joined'] = False
                    st.session_state['customer_page'] = 'my_bookings'
                    st.rerun()
            with col2:
                if st.button("Browse More Sessions", use_container_width=True):
                    st.session_state['waitlist_joined'] = False
                    st.rerun()
            
            st.stop()
        
        # If a session is selected for booking
        if st.session_state['booking_session_id']:
            show_booking_confirmation(member_id, st.session_state['booking_session_id'])
            return
        
        # Filter options
        col1, col2 = st.columns([2, 1])
        
        with col1:
            session_type_filter = st.selectbox(
                "Session Type",
                ["All", "Personal Training", "Group Class", "Yoga", "CrossFit", "Cardio"]
            )
        
        with col2:
            days_ahead = st.selectbox("Show Next", [7, 14, 30], index=1)
        
        st.divider()
        
        # Get available sessions
        available_sessions = session_ops.get_available_sessions(days_ahead)
        
        # Filter by type
        if session_type_filter != "All":
            filter_type = session_type_filter.lower().replace(" ", "_")
            available_sessions = [s for s in available_sessions if s['session_type'] == filter_type]
        
        if available_sessions and len(available_sessions) > 0:
            st.success(f"✨ Found {len(available_sessions)} available sessions")
            
            # Get member's current bookings and waitlists
            booking_ops = BookingOperations()
            
            from core.database import get_db_connection
            connection = get_db_connection()
            cursor = connection.cursor(dictionary=True)
            
            # Get booked session IDs
            cursor.execute("""
                SELECT session_id FROM booking
                WHERE member_id = %s AND status = 'confirmed'
            """, (member_id,))
            booked_sessions = [row['session_id'] for row in cursor.fetchall()]
            
            # Get waitlisted session IDs
            cursor.execute("""
                SELECT session_id, position FROM session_waitlist
                WHERE member_id = %s AND status = 'waiting'
            """, (member_id,))
            waitlist_data = {row['session_id']: row['position'] for row in cursor.fetchall()}
            
            cursor.close()
            connection.close()
            
            for session in available_sessions:
                session_id = session['session_id']
                
                with st.container():
                    st.markdown(f"### 🏋️ {session['session_type'].replace('_', ' ').title()}")
                    
                    col1, col2 = st.columns([2, 1])
                    
                    with col1:
                        st.write(f"**Trainer:** {session['trainer_name']}")
                        st.write(f"**Specialization:** {session['specialization']}")
                        st.write(f"**Location:** {session['location']}")
                        st.write(f"**Date:** {session['session_date']}")
                        st.write(f"**Time:** {session['start_time']} - {session['end_time']}")
                        
                        # Availability indicator
                        spots_left = session['available_spots']
                        if spots_left > 5:
                            st.success(f"✓ {spots_left} spots available")
                        elif spots_left > 0:
                            st.warning(f"⚠️ Only {spots_left} spots left!")
                        else:
                            st.error("❌ Fully booked")
                    
                    with col2:
                        # Check if already booked
                        if session_id in booked_sessions:
                            st.success("✓ Already Booked")
                        
                        # Check if on waitlist
                        elif session_id in waitlist_data:
                            st.info(f"📋 On Waitlist (#{waitlist_data[session_id]})")
                        
                        # Show appropriate button
                        elif spots_left > 0:
                            if st.button(
                                "Book This Session",
                                key=f"book_{session_id}",
                                type="primary",
                                use_container_width=True
                            ):
                                st.session_state['booking_session_id'] = session_id
                                st.rerun()
                        else:
                            if st.button(
                                "Join Waitlist",
                                key=f"waitlist_{session_id}",
                                use_container_width=True
                            ):
                                try:
                                    position = booking_ops.join_waitlist(session_id, member_id)
                                    
                                    # Send notification
                                    notif_ops = NotificationOperations()
                                    notif_ops.create_notification(
                                        user_id=get_user_id(),
                                        title='📋 Waitlist Joined',
                                        message=f'You joined the waitlist for {session["session_type"].replace("_", " ").title()} on {session["session_date"]} at {session["start_time"]}. Position: #{position}',
                                        notification_type='booking'
                                    )
                                    
                                    st.session_state['waitlist_joined'] = True
                                    st.session_state['waitlist_position'] = position
                                    st.rerun()
                                
                                except Exception as e:
                                    st.error(f"Error: {str(e)}")
                    
                    st.divider()
        else:
            st.info("No available sessions found. Please check back later or adjust your filters.")
    
    except Exception as e:
        st.error(f"Error loading sessions: {str(e)}")
        import traceback
        st.error(traceback.format_exc())


def show_booking_confirmation(member_id, session_id):
    """Show booking confirmation form."""
    st.subheader("📋 Confirm Your Booking")
    
    try:
        # Get session details
        session_ops = SessionOperations()
        session = session_ops.get_session_details(session_id)
        
        if not session:
            st.error("Session not found")
            st.session_state['booking_session_id'] = None
            return
        
        # Display session details
        st.info(f"""
        **Session:** {session['session_type'].replace('_', ' ').title()}  
        **Trainer:** {session['trainer_name']}  
        **Date:** {session['session_date']}  
        **Time:** {session['start_time']} - {session['end_time']}  
        **Location:** {session['location']}
        """)
        
        # Booking form
        with st.form("booking_confirmation_form"):
            notes = st.text_area("Special requests or notes (optional)", 
                                placeholder="Any special requirements or questions for the trainer?")
            
            col1, col2 = st.columns(2)
            
            with col1:
                confirm = st.form_submit_button("✓ Confirm Booking", type="primary", use_container_width=True)
            
            with col2:
                cancel = st.form_submit_button("Cancel", use_container_width=True)
            
            if cancel:
                st.session_state['booking_session_id'] = None
                st.rerun()
            
            if confirm:
                try:
                    booking_ops = BookingOperations()
                    result = booking_ops.create_booking(
                        session_id,
                        member_id,
                        notes if notes else None
                    )
                    
                    # Set completion flag
                    st.session_state['booking_completed'] = True
                    st.session_state['booking_session_id'] = None
                    st.rerun()
                
                except Exception as e:
                    st.error(f"Booking failed: {str(e)}")
    
    except Exception as e:
        st.error(f"Error: {str(e)}")


def show_my_bookings(member_id):
    """Display member's bookings and waitlists."""
    show_header("🎫 My Bookings & Waitlists", "View and manage your sessions")
    
    try:
        from core.database import get_db_connection
        
        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)
        
        # Get confirmed bookings
        cursor.execute("""
            SELECT 
                b.booking_id,
                b.session_id,
                s.session_type,
                s.session_date,
                s.start_time,
                s.end_time,
                s.location,
                CONCAT(t.first_name, ' ', t.last_name) as trainer_name,
                b.status
            FROM booking b
            JOIN session s ON b.session_id = s.session_id
            JOIN trainer t ON s.trainer_id = t.trainer_id
            WHERE b.member_id = %s AND s.session_date >= CURDATE() AND b.status = 'confirmed'
            ORDER BY s.session_date, s.start_time
        """, (member_id,))
        
        bookings = cursor.fetchall()
        
        # Get waitlists
        cursor.execute("""
            SELECT 
                w.waitlist_id,
                w.session_id,
                w.position,
                w.join_date,
                s.session_type,
                s.session_date,
                s.start_time,
                s.end_time,
                s.location,
                CONCAT(t.first_name, ' ', t.last_name) as trainer_name
            FROM session_waitlist w
            JOIN session s ON w.session_id = s.session_id
            JOIN trainer t ON s.trainer_id = t.trainer_id
            WHERE w.member_id = %s AND w.status = 'waiting' AND s.session_date >= CURDATE()
            ORDER BY s.session_date, s.start_time
        """, (member_id,))
        
        waitlists = cursor.fetchall()
        
        cursor.close()
        connection.close()
        
        # CONFIRMED BOOKINGS SECTION
        st.subheader("✅ Confirmed Bookings")
        
        if bookings and len(bookings) > 0:
            st.success(f"You have {len(bookings)} upcoming session(s)")
            st.info("💡 Session bookings are included in your monthly membership")
            st.divider()
            
            for booking in bookings:
                with st.container():
                    col1, col2, col3 = st.columns([2, 2, 1])
                    
                    with col1:
                        st.write(f"### {booking['session_type'].replace('_', ' ').title()}")
                        st.write(f"**Trainer:** {booking['trainer_name']}")
                        st.write(f"**Location:** {booking['location']}")
                    
                    with col2:
                        st.write(f"📅 **Date:** {booking['session_date']}")
                        st.write(f"🕒 **Time:** {booking['start_time']} - {booking['end_time']}")
                        st.success("✓ Confirmed")
                    
                    with col3:
                        cancel_key = f"cancel_{booking['booking_id']}"
                        confirm_key = f"confirm_cancel_{booking['booking_id']}"
                        
                        if st.button("Cancel Booking", key=cancel_key, type="secondary", use_container_width=True):
                            st.session_state[confirm_key] = True
                        
                        if st.session_state.get(confirm_key, False):
                            st.warning("Sure?")
                            col_a, col_b = st.columns(2)
                            
                            with col_a:
                                if st.button("Yes", key=f"yes_{booking['booking_id']}", use_container_width=True):
                                    try:
                                        booking_ops = BookingOperations()
                                        booking_ops.cancel_booking(booking['booking_id'], member_id)
                                        st.session_state[confirm_key] = False
                                        st.success("Booking cancelled! Next waitlist member notified.")
                                        st.rerun()
                                    except Exception as e:
                                        st.error(f"Error: {str(e)}")
                            
                            with col_b:
                                if st.button("No", key=f"no_{booking['booking_id']}", use_container_width=True):
                                    st.session_state[confirm_key] = False
                                    st.rerun()
                    
                    st.divider()
        else:
            st.info("📭 No upcoming bookings")
            if st.button("Browse Available Sessions", type="primary", use_container_width=True, key="browse_from_bookings"):
                st.session_state['customer_page'] = 'book_session'
                st.rerun()
        
        st.divider()
        
        # WAITLISTS SECTION
        st.subheader("⏳ Waitlists")
        
        if waitlists and len(waitlists) > 0:
            st.info(f"You're on {len(waitlists)} waitlist(s)")
            st.write("💡 You'll be notified when a spot opens up")
            st.divider()
            
            for wait in waitlists:
                with st.container():
                    col1, col2, col3 = st.columns([2, 1, 1])
                    
                    with col1:
                        st.write(f"### {wait['session_type'].replace('_', ' ').title()}")
                        st.write(f"**Trainer:** {wait['trainer_name']}")
                        st.write(f"**Location:** {wait['location']}")
                        st.write(f"📅 {wait['session_date']} at {wait['start_time']}")
                    
                    with col2:
                        st.metric("Position", f"#{wait['position']}")
                        join_date = wait['join_date']
                        if isinstance(join_date, datetime):
                            join_date = join_date.strftime("%b %d")
                        st.caption(f"Joined: {join_date}")
                    
                    with col3:
                        leave_key = f"leave_{wait['waitlist_id']}"
                        confirm_leave_key = f"confirm_leave_{wait['waitlist_id']}"
                        
                        if st.button("Leave Waitlist", key=leave_key, use_container_width=True):
                            st.session_state[confirm_leave_key] = True
                        
                        if st.session_state.get(confirm_leave_key, False):
                            st.warning("Sure?")
                            col_a, col_b = st.columns(2)
                            
                            with col_a:
                                if st.button("Yes", key=f"yes_leave_{wait['waitlist_id']}", use_container_width=True):
                                    try:
                                        booking_ops = BookingOperations()
                                        booking_ops.leave_waitlist(wait['session_id'], member_id)
                                        st.session_state[confirm_leave_key] = False
                                        st.success("Left waitlist")
                                        st.rerun()
                                    except Exception as e:
                                        st.error(f"Error: {str(e)}")
                            
                            with col_b:
                                if st.button("No", key=f"no_leave_{wait['waitlist_id']}", use_container_width=True):
                                    st.session_state[confirm_leave_key] = False
                                    st.rerun()
                    
                    st.divider()
        else:
            st.info("📭 No active waitlists")
            st.write("Join a waitlist when sessions are full to be notified when spots open up!")
    
    except Exception as e:
        st.error(f"Error loading bookings: {str(e)}")
        import traceback
        st.error(traceback.format_exc())


def show_subscription(member_id, user_id):
    """Display subscription and payment management - NEW FEATURE."""
    show_header("💳 Subscription & Payments", "Manage your membership and payments")
    
    try:
        member_ops = MemberOperations()
        payment_ops = PaymentOperations()
        
        # Get member details
        member = member_ops.get_member(member_id)
        
        if not member:
            st.error("Member information not found")
            return
        
        current_plan = member['membership_type']
        
        # Check if payment was just completed
        if st.session_state.get('payment_completed', False):
            st.success("🎉 Payment Successful!")
            st.balloons()
            st.info("✅ Your subscription has been renewed. Thank you!")
            
            if st.button("Back to Subscription", use_container_width=True):
                st.session_state['payment_completed'] = False
                st.rerun()
            
            st.stop()
        
        # Current subscription info
        st.subheader("📊 Current Subscription")
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.metric("Current Plan", current_plan.upper())
        
        with col2:
            monthly_fee = config.MEMBERSHIP_PRICES[current_plan]
            st.metric("Monthly Fee", f"${monthly_fee:.2f}")
        
        with col3:
            # Calculate next payment date (30 days from join date or last payment)
            payment_history = payment_ops.get_payment_history(member_id)
            
            if payment_history and len(payment_history) > 0:
                last_payment = payment_history[0]['payment_date']
                if isinstance(last_payment, str):
                    last_payment = datetime.strptime(last_payment, "%Y-%m-%d %H:%M:%S").date()
                elif isinstance(last_payment, datetime):
                    last_payment = last_payment.date()
                
                next_payment = last_payment + timedelta(days=30)
            else:
                # Use join date
                join_date = member['join_date']
                if isinstance(join_date, str):
                    join_date = datetime.strptime(join_date, "%Y-%m-%d").date()
                elif isinstance(join_date, datetime):
                    join_date = join_date.date()
                
                next_payment = join_date + timedelta(days=30)
            
            st.metric("Next Payment", next_payment.strftime("%b %d, %Y"))
        
        st.divider()
        
        # Payment section
        st.subheader("💰 Make a Payment")
        
        col1, col2 = st.columns([2, 1])
        
        with col1:
            st.info(f"""
            **Monthly Subscription Payment**  
            Plan: {current_plan.upper()}  
            Amount: ${monthly_fee:.2f}
            
            Your membership includes:
            - Full gym access
            - Session bookings
            - Progress tracking
            - Personalized workout plans
            """)
        
        with col2:
            st.markdown("### Payment")
            
            if st.button("💳 Pay Now", type="primary", use_container_width=True, key="pay_now"):
                # Process payment
                try:
                    # Record payment
                    transaction_ref = f"TXN-{member_id}-{datetime.now().strftime('%Y%m%d%H%M%S')}"
                    
                    payment_ops.record_payment(
                        member_id=member_id,
                        amount=monthly_fee,
                        payment_method='online',
                        payment_type='membership',
                        description=f"{current_plan.title()} Monthly Membership",
                        transaction_ref=transaction_ref
                    )
                    
                    # Create notification for customer
                    notif_ops = NotificationOperations()
                    notif_ops.create_notification(
                        user_id=user_id,
                        title='💳 Payment Successful',
                        message=f'Your payment of ${monthly_fee:.2f} for {current_plan.title()} membership has been processed successfully. Transaction: {transaction_ref}',
                        notification_type='payment'
                    )
                    
                    # Create notification for admin
                    # Get admin user_id (assuming admin is user_id = 1)
                    notif_ops.create_notification(
                        user_id=1,
                        title='💰 New Payment Received',
                        message=f'Payment of ${monthly_fee:.2f} received from {member["full_name"]} (Member ID: {member_id}) for {current_plan.title()} membership. Transaction: {transaction_ref}',
                        notification_type='payment'
                    )
                    
                    # Set payment completed flag
                    st.session_state['payment_completed'] = True
                    st.rerun()
                
                except Exception as e:
                    st.error(f"Payment failed: {str(e)}")
        
        st.divider()
        
        # Plan upgrade/downgrade section
        st.subheader("🔄 Change Your Plan")
        
        # Show available plans
        plans = {
            'basic': {
                'name': 'Basic',
                'price': 29.00,
                'features': ['Gym Access', 'Basic Equipment', 'Locker Room']
            },
            'premium': {
                'name': 'Premium',
                'price': 49.00,
                'features': ['All Basic Features', 'Group Classes', 'Sauna Access', '1 PT Session/month']
            },
            'vip': {
                'name': 'VIP',
                'price': 99.00,
                'features': ['All Premium Features', 'Unlimited PT Sessions', 'Nutrition Consulting', 'Priority Booking']
            }
        }
        
        col1, col2, col3 = st.columns(3)
        
        for idx, (plan_key, plan_info) in enumerate(plans.items()):
            with [col1, col2, col3][idx]:
                is_current = plan_key == current_plan
                
                # Card styling
                if is_current:
                    st.success(f"**{plan_info['name']}** - Current Plan")
                else:
                    st.info(f"**{plan_info['name']}**")
                
                st.markdown(f"### ${plan_info['price']:.2f}/month")
                
                for feature in plan_info['features']:
                    st.write(f"✓ {feature}")
                
                if not is_current:
                    if st.button(
                        f"Switch to {plan_info['name']}",
                        key=f"switch_{plan_key}",
                        use_container_width=True
                    ):
                        # Show confirmation
                        st.session_state[f'confirm_switch_{plan_key}'] = True
                        st.rerun()
                else:
                    st.button("Current Plan", disabled=True, use_container_width=True)
        
        # Handle plan switch confirmations
        for plan_key, plan_info in plans.items():
            if st.session_state.get(f'confirm_switch_{plan_key}', False):
                st.divider()
                st.warning(f"⚠️ Confirm Plan Change to {plan_info['name']}")
                
                price_diff = plan_info['price'] - plans[current_plan]['price']
                
                if price_diff > 0:
                    st.info(f"Your new monthly fee will be ${plan_info['price']:.2f} (${price_diff:.2f} more)")
                else:
                    st.info(f"Your new monthly fee will be ${plan_info['price']:.2f} (${abs(price_diff):.2f} less)")
                
                col1, col2 = st.columns(2)
                
                with col1:
                    if st.button("✓ Confirm Change", type="primary", use_container_width=True, key=f"confirm_yes_{plan_key}"):
                        try:
                            # Update membership type in database
                            from core.database import get_db_connection
                            
                            connection = get_db_connection()
                            cursor = connection.cursor()
                            
                            update_query = "UPDATE member SET membership_type = %s WHERE member_id = %s"
                            cursor.execute(update_query, (plan_key, member_id))
                            connection.commit()
                            
                            cursor.close()
                            connection.close()
                            
                            # Create notifications
                            notif_ops = NotificationOperations()
                            
                            # Notify customer
                            notif_ops.create_notification(
                                user_id=user_id,
                                title='🔄 Plan Changed Successfully',
                                message=f'Your membership has been upgraded to {plan_info["name"]}. Your new monthly fee is ${plan_info["price"]:.2f}.',
                                notification_type='system'
                            )
                            
                            # Notify admin
                            notif_ops.create_notification(
                                user_id=1,
                                title='🔄 Member Plan Change',
                                message=f'{member["full_name"]} (Member ID: {member_id}) changed their plan from {current_plan.title()} to {plan_info["name"]}.',
                                notification_type='system'
                            )
                            
                            st.success(f"✅ Plan changed to {plan_info['name']}!")
                            st.session_state[f'confirm_switch_{plan_key}'] = False
                            st.rerun()
                        
                        except Exception as e:
                            st.error(f"Failed to change plan: {str(e)}")
                
                with col2:
                    if st.button("✗ Cancel", use_container_width=True, key=f"confirm_no_{plan_key}"):
                        st.session_state[f'confirm_switch_{plan_key}'] = False
                        st.rerun()
        
        st.divider()
        
        # Payment history
        st.subheader("📜 Payment History")
        
        payment_history = payment_ops.get_payment_history(member_id)
        
        if payment_history and len(payment_history) > 0:
            for payment in payment_history[:10]:  # Show last 10
                with st.container():
                    col1, col2, col3, col4 = st.columns([2, 2, 2, 1])
                    
                    with col1:
                        st.write(f"**{payment['description']}**")
                    
                    with col2:
                        st.write(f"💳 ${payment['amount']:.2f}")
                    
                    with col3:
                        payment_date = payment['payment_date']
                        if isinstance(payment_date, datetime):
                            payment_date = payment_date.strftime("%b %d, %Y")
                        st.write(f"📅 {payment_date}")
                    
                    with col4:
                        if payment['status'] == 'completed':
                            st.success("✓ Paid")
                        else:
                            st.warning(payment['status'].title())
                    
                    st.divider()
        else:
            st.info("No payment history yet")
    
    except Exception as e:
        st.error(f"Error loading subscription: {str(e)}")


def show_progress(member_id):
    """Display progress section."""
    from shared.charts import show_progress_chart
    
    show_header("📈 Fitness Progress", "Track your fitness journey")
    
    try:
        progress_ops = ProgressOperations()
        progress = progress_ops.get_progress_summary(member_id)
        
        if progress:
            # Progress metrics
            st.subheader("📊 Overall Statistics")
            
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                st.metric("Total Workouts", progress['total_workouts'])
            
            with col2:
                st.metric("Calories Burned", f"{progress['total_calories_burned']:,.0f}")
            
            with col3:
                st.metric("Current Streak", f"{progress['current_streak_days']} days")
            
            with col4:
                score = progress['performance_score']
                st.metric("Performance Score", f"{score:.1f}/100")
            
            st.divider()
            
            # Performance category
            category = progress.get('performance_category', 'N/A')
            if category == 'Excellent':
                st.success(f"🌟 Performance Level: **{category}** - Keep up the amazing work!")
            elif category == 'Good':
                st.info(f"💪 Performance Level: **{category}** - You're doing great!")
            elif category == 'Average':
                st.warning(f"👍 Performance Level: **{category}** - Keep pushing forward!")
            else:
                st.error(f"📊 Performance Level: **{category}** - Let's get moving!")
            
            st.divider()
            
            # Progress chart
            st.subheader("📈 Progress Over Time")
            chart_data = progress_ops.get_progress_over_time(member_id, 30)
            show_progress_chart(chart_data, "Last 30 Days")
            
            st.divider()
            
            # Personal bests
            st.subheader("🏆 Personal Bests")
            personal_bests = progress_ops.get_personal_bests(member_id)
            
            if personal_bests and len(personal_bests) > 0:
                for pb in personal_bests[:10]:  # Show top 10
                    with st.container():
                        col1, col2, col3 = st.columns([3, 2, 2])
                        with col1:
                            st.write(f"**{pb['exercise_name']}** ({pb['category']})")
                        with col2:
                            if pb['best_weight']:
                                st.write(f"🏋️ {pb['best_weight']} lbs")
                            elif pb['best_reps']:
                                st.write(f"💪 {pb['best_reps']} reps")
                            elif pb['best_duration_minutes']:
                                st.write(f"⏱️ {pb['best_duration_minutes']} min")
                        with col3:
                            st.write(f"📅 {pb['achieved_date']}")
                        st.divider()
            else:
                st.info("Start working out to set your personal records!")
        else:
            st.info("📊 No progress data yet")
            st.write("Start logging workouts to track your fitness journey!")
            
            if st.button("Log Your First Workout", type="primary", use_container_width=True):
                st.session_state['customer_page'] = 'log_workout'
                st.rerun()
    
    except Exception as e:
        st.error(f"Error loading progress: {str(e)}")


def show_notifications(user_id):
    """Display notifications section."""
    show_header("🔔 Notifications", "Stay updated with your gym activity")
    
    try:
        notif_ops = NotificationOperations()
        notifications = notif_ops.get_user_notifications(user_id, unread_only=False)
        
        if notifications and len(notifications) > 0:
            # Count unread
            unread_count = sum(1 for n in notifications if not n['is_read'])
            
            if unread_count > 0:
                st.info(f"You have {unread_count} unread notification(s)")
            
            st.divider()
            
            for notif in notifications:
                with st.container():
                    col1, col2 = st.columns([5, 1])
                    
                    with col1:
                        icon = "🔵" if not notif['is_read'] else "⚪"
                        st.write(f"{icon} **{notif['title']}**")
                        st.write(notif['message'])
                        st.caption(f"*{notif['created_at']}*")
                    
                    with col2:
                        if not notif['is_read']:
                            if st.button("✓", key=f"read_{notif['notification_id']}", help="Mark as read"):
                                notif_ops.mark_as_read(notif['notification_id'])
                                st.rerun()
                    
                    st.divider()
        else:
            st.info("📭 No notifications")
    
    except Exception as e:
        st.error(f"Error loading notifications: {str(e)}")