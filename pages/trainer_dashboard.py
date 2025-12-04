"""
Trainer Dashboard
Professional dashboard for gym trainers with full CRUD operations.
"""

import streamlit as st
from datetime import date, datetime, timedelta
from core.auth import get_trainer_id, get_user_id  # ← Make sure get_user_id is here
from shared.components import show_header, show_sidebar
from features.trainer.operations import TrainerOperations
from features.session.operations import SessionOperations
from features.workout_plan.operations import WorkoutPlanOperations
from features.notification.operations import NotificationOperations  # ← Make sure this is here
from core.utils import validate_phone


def show():
    """Display trainer dashboard."""
    
    # Initialize navigation state
    if 'trainer_page' not in st.session_state:
        st.session_state['trainer_page'] = 'overview'
    
    # Sidebar with navigation
    show_trainer_sidebar()
    
    # Get trainer ID
    trainer_id = get_trainer_id()
    user_id = get_user_id()
    
    if not trainer_id:
        st.error("Trainer information not found")
        return
    
    # Route to appropriate page
    page = st.session_state['trainer_page']
    
    if page == 'overview':
        show_overview(trainer_id)
    elif page == 'personal_info':
        show_personal_info(trainer_id)
    elif page == 'my_clients':
        show_clients(trainer_id)
    elif page == 'my_schedule':
        show_schedule(trainer_id)
    elif page == 'workout_plans':
        show_workout_plans(trainer_id)
    elif page == 'notifications':
        show_notifications(user_id)


def show_trainer_sidebar():
    """Display trainer sidebar with navigation."""
    with st.sidebar:
        st.markdown(f"### 👨‍🏫 {st.session_state.get('name', 'Trainer')}")
        st.markdown(f"**Email:** {st.session_state.get('email', 'N/A')}")
        
        st.divider()
        
        # Get unread notification count
        try:
            user_id = get_user_id()
            notif_ops = NotificationOperations()
            unread_count = notif_ops.get_unread_count(user_id)
        except:
            unread_count = 0
        
        # Navigation menu
        st.markdown("### 📌 Navigation")
        
        if st.button("📊 Dashboard", use_container_width=True, 
                    type="primary" if st.session_state['trainer_page'] == 'overview' else "secondary"):
            st.session_state['trainer_page'] = 'overview'
            st.rerun()
        
        if st.button("👤 Personal Info", use_container_width=True,
                    type="primary" if st.session_state['trainer_page'] == 'personal_info' else "secondary"):
            st.session_state['trainer_page'] = 'personal_info'
            st.rerun()
        
        if st.button("👥 My Clients", use_container_width=True,
                    type="primary" if st.session_state['trainer_page'] == 'my_clients' else "secondary"):
            st.session_state['trainer_page'] = 'my_clients'
            st.rerun()
        
        if st.button("📅 My Schedule", use_container_width=True,
                    type="primary" if st.session_state['trainer_page'] == 'my_schedule' else "secondary"):
            st.session_state['trainer_page'] = 'my_schedule'
            st.rerun()
        
        if st.button("💪 Workout Plans", use_container_width=True,
                    type="primary" if st.session_state['trainer_page'] == 'workout_plans' else "secondary"):
            st.session_state['trainer_page'] = 'workout_plans'
            st.rerun()
        
        # Notifications button with badge
        notification_label = f"🔔 Notifications ({unread_count})" if unread_count > 0 else "🔔 Notifications"
        
        if st.button(notification_label, use_container_width=True,
                    type="primary" if st.session_state['trainer_page'] == 'notifications' else "secondary"):
            st.session_state['trainer_page'] = 'notifications'
            st.rerun()
        
        st.divider()
        
        # Logout button
        from core.auth import logout
        if st.button("🚪 Logout", use_container_width=True, type="secondary"):
            logout()
            st.rerun()


def show_overview(trainer_id):
    """Display overview section."""
    show_header("📊 Trainer Dashboard", "Manage your training sessions and clients")
    
    try:
        trainer_ops = TrainerOperations()
        stats = trainer_ops.get_trainer_stats(trainer_id)
        
        if stats:
            # Display stats
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                st.metric("Total Sessions", stats.get('total_sessions', 0))
            
            with col2:
                st.metric("Completed", stats.get('completed_sessions', 0))
            
            with col3:
                st.metric("Total Clients", stats.get('total_clients', 0))
            
            with col4:
                st.metric("Workout Plans", stats.get('total_plans', 0))
            
            st.divider()
            
            # Quick actions
            st.subheader("⚡ Quick Actions")
            col1, col2, col3 = st.columns(3)
            
            with col1:
                if st.button("👥 View Clients", use_container_width=True, type="primary"):
                    st.session_state['trainer_page'] = 'my_clients'
                    st.rerun()
            
            with col2:
                if st.button("📅 Manage Schedule", use_container_width=True):
                    st.session_state['trainer_page'] = 'my_schedule'
                    st.rerun()
            
            with col3:
                if st.button("💪 Workout Plans", use_container_width=True):
                    st.session_state['trainer_page'] = 'workout_plans'
                    st.rerun()
            
            st.divider()
            
            # Today's schedule
            st.subheader("📅 Today's Sessions")
            session_ops = SessionOperations()
            today_sessions = session_ops.get_todays_sessions()
            
            # Filter for this trainer
            trainer_sessions = [s for s in today_sessions if s.get('trainer_id') == trainer_id]
            
            if trainer_sessions and len(trainer_sessions) > 0:
                for session in trainer_sessions:
                    with st.container():
                        col1, col2, col3, col4 = st.columns([2, 2, 1, 1])
                        with col1:
                            st.write(f"**{session['session_type'].replace('_', ' ').title()}**")
                        with col2:
                            st.write(f"🕒 {session['start_time']} - {session['end_time']}")
                        with col3:
                            st.write(f"📍 {session['location']}")
                        with col4:
                            st.write(f"👥 {session['current_bookings']}/{session['max_capacity']}")
                        st.divider()
            else:
                st.info("No sessions scheduled for today")
        else:
            st.info("Loading trainer statistics...")
        
    except Exception as e:
        st.error(f"Error loading overview: {str(e)}")


def show_personal_info(trainer_id):
    """Display and edit trainer personal information."""
    
    # Custom CSS for styling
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
        # Get trainer details from database
        from core.database import get_db_connection
        
        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)
        
        query = """
        SELECT 
            t.trainer_id,
            t.user_id,
            t.first_name,
            t.last_name,
            CONCAT(t.first_name, ' ', t.last_name) AS full_name,
            u.email,
            t.phone,
            t.specialization,
            t.qualification,
            t.hire_date,
            DATEDIFF(CURDATE(), t.hire_date) AS days_employed,
            t.status
        FROM trainer t
        JOIN user u ON t.user_id = u.user_id
        WHERE t.trainer_id = %s
        """
        
        cursor.execute(query, (trainer_id,))
        trainer = cursor.fetchone()
        
        cursor.close()
        connection.close()
        
        if not trainer:
            st.error("Trainer information not found")
            return
        
        # Check if update was successful
        if st.session_state.get('profile_updated', False):
            st.success("✅ Your profile has been updated successfully!")
            st.balloons()
            st.session_state['profile_updated'] = False
        
        # Profile Banner
        st.markdown(f"""
        <div class="profile-banner">
            <h1 style='margin: 0; font-size: 2rem;'>👨‍🏫 {trainer['full_name']}</h1>
            <p style='margin: 0.5rem 0 0 0; font-size: 1.1rem; opacity: 0.9;'>Trainer - {trainer['specialization']}</p>
        </div>
        """, unsafe_allow_html=True)
        
        # Two columns layout
        col1, col2 = st.columns([1.2, 1])
        
        with col1:
            st.markdown("### 📋 Your Information")
            
            # Personal Information
            st.markdown("<div class='info-section'>", unsafe_allow_html=True)
            st.markdown("**Personal Details**")
            
            col_a, col_b = st.columns(2)
            with col_a:
                st.markdown(f"""
                <div style='margin: 1rem 0;'>
                    <div class='info-label'>Full Name</div>
                    <div class='info-value'>{trainer['full_name']}</div>
                </div>
                """, unsafe_allow_html=True)
            
            with col_b:
                st.markdown(f"""
                <div style='margin: 1rem 0;'>
                    <div class='info-label'>Specialization</div>
                    <div class='info-value'>{trainer['specialization']}</div>
                </div>
                """, unsafe_allow_html=True)
            
            st.markdown("</div>", unsafe_allow_html=True)
            
            # Contact Information
            st.markdown("<div class='info-section'>", unsafe_allow_html=True)
            st.markdown("**Contact Information**")
            
            st.markdown(f"""
            <div style='margin: 1rem 0;'>
                <div class='info-label'>Email Address</div>
                <div class='info-value'>{trainer['email']}</div>
            </div>
            """, unsafe_allow_html=True)
            
            st.markdown(f"""
            <div style='margin: 1rem 0;'>
                <div class='info-label'>Phone Number</div>
                <div class='info-value'>{trainer['phone']}</div>
            </div>
            """, unsafe_allow_html=True)
            
            st.markdown("</div>", unsafe_allow_html=True)
            
            # Professional Information
            st.markdown("<div class='info-section'>", unsafe_allow_html=True)
            st.markdown("**Professional Information**")
            
            st.markdown(f"""
            <div style='margin: 1rem 0;'>
                <div class='info-label'>Qualification</div>
                <div class='info-value'>{trainer['qualification']}</div>
            </div>
            """, unsafe_allow_html=True)
            
            col_c, col_d = st.columns(2)
            with col_c:
                st.markdown(f"""
                <div style='margin: 1rem 0;'>
                    <div class='info-label'>Hire Date</div>
                    <div class='info-value'>{trainer['hire_date']}</div>
                </div>
                """, unsafe_allow_html=True)
            
            with col_d:
                days = trainer['days_employed']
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
                    <div class='info-label'>Time with Us</div>
                    <div class='info-value'>{duration_text}</div>
                </div>
                """, unsafe_allow_html=True)
            
            st.markdown("</div>", unsafe_allow_html=True)
        
        with col2:
            st.markdown("### ✏️ Edit Profile")
            
            st.markdown("<div class='edit-section'>", unsafe_allow_html=True)
            
            st.info("💡 Update your contact information below")
            
            # Edit form
            with st.form("edit_trainer_profile", clear_on_submit=False):
                
                # Name fields
                st.markdown("**Name**")
                col_a, col_b = st.columns(2)
                with col_a:
                    first_name = st.text_input(
                        "First Name",
                        value=trainer['first_name'],
                        label_visibility="collapsed",
                        placeholder="First name"
                    )
                with col_b:
                    last_name = st.text_input(
                        "Last Name",
                        value=trainer['last_name'],
                        label_visibility="collapsed",
                        placeholder="Last name"
                    )
                
                st.markdown("<br>", unsafe_allow_html=True)
                
                # Phone
                st.markdown("**Phone Number**")
                phone = st.text_input(
                    "Phone",
                    value=trainer['phone'],
                    label_visibility="collapsed",
                    placeholder="10-digit phone number"
                )
                
                st.markdown("<br>", unsafe_allow_html=True)
                
                # Specialization
                st.markdown("**Specialization**")
                specialization = st.selectbox(
                    "Spec",
                    ['Strength Training', 'Cardio', 'Yoga', 'CrossFit', 'Pilates', 
                     'HIIT', 'Personal Training', 'Nutrition', 'Sports Training'],
                    index=['Strength Training', 'Cardio', 'Yoga', 'CrossFit', 'Pilates', 
                           'HIIT', 'Personal Training', 'Nutrition', 'Sports Training'].index(trainer['specialization'])
                    if trainer['specialization'] in ['Strength Training', 'Cardio', 'Yoga', 'CrossFit', 'Pilates', 'HIIT', 'Personal Training', 'Nutrition', 'Sports Training']
                    else 0,
                    label_visibility="collapsed"
                )
                
                st.markdown("<br>", unsafe_allow_html=True)
                
                # Qualification
                st.markdown("**Qualification**")
                qualification = st.text_area(
                    "Qual",
                    value=trainer['qualification'],
                    label_visibility="collapsed",
                    placeholder="Your certifications and qualifications",
                    height=100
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
                    
                    if not qualification or len(qualification) < 10:
                        errors.append("Qualification must be at least 10 characters")
                    
                    if errors:
                        for error in errors:
                            st.error(error)
                    else:
                        try:
                            # Update database
                            connection = get_db_connection()
                            cursor = connection.cursor()
                            
                            update_query = """
                            UPDATE trainer 
                            SET first_name = %s, 
                                last_name = %s, 
                                phone = %s,
                                specialization = %s,
                                qualification = %s
                            WHERE trainer_id = %s
                            """
                            
                            cursor.execute(update_query, (
                                first_name, 
                                last_name, 
                                phone,
                                specialization,
                                qualification,
                                trainer_id
                            ))
                            
                            connection.commit()
                            
                            cursor.close()
                            connection.close()
                            
                            # Update session state
                            st.session_state['name'] = f"{first_name} {last_name}"
                            
                            # Create notification
                            notif_ops = NotificationOperations()
                            notif_ops.create_notification(
                                user_id=get_user_id(),
                                title='✅ Profile Updated',
                                message='Your personal information has been successfully updated.',
                                notification_type='system'
                            )
                            
                            st.session_state['profile_updated'] = True
                            st.rerun()
                        
                        except Exception as e:
                            st.error(f"Failed to update profile: {str(e)}")
            
            st.markdown("</div>", unsafe_allow_html=True)
            
            # Back button
            if st.button("← Back to Dashboard", use_container_width=True):
                st.session_state['trainer_page'] = 'overview'
                st.rerun()
        
        # Help section
        st.divider()
        with st.expander("❓ Help & Information"):
            st.markdown("""
            **Can I change my email address?**  
            For security reasons, email changes must be done by contacting gym administration.
            
            **How do I update my certifications?**  
            Edit the qualification field above with your current certifications.
            
            **Can I change my specialization?**  
            Yes, select from the dropdown menu and save your changes.
            """)
    
    except Exception as e:
        st.error(f"Error loading profile: {str(e)}")


def show_clients(trainer_id):
    """Display trainer's clients."""
    show_header("👥 My Clients", "Manage your training clients")
    
    try:
        trainer_ops = TrainerOperations()
        clients = trainer_ops.get_trainer_clients(trainer_id)
        
        if clients and len(clients) > 0:
            st.success(f"You have {len(clients)} active client{'s' if len(clients) != 1 else ''}")
            
            # Search and filter
            search = st.text_input("🔍 Search clients", placeholder="Search by name...")
            
            # Filter clients
            filtered_clients = clients
            if search:
                filtered_clients = [c for c in clients if search.lower() in c['member_name'].lower()]
            
            st.divider()
            
            for client in filtered_clients:
                with st.expander(f"👤 {client['member_name']} - {client['membership_type'].title()}"):
                    col1, col2 = st.columns(2)
                    
                    with col1:
                        st.write(f"**📧 Email:** {client['email']}")
                        st.write(f"**📱 Phone:** {client['phone']}")
                        st.write(f"**📅 Member Since:** {client['join_date']}")
                    
                    with col2:
                        st.write(f"**💪 Total Workouts:** {client.get('total_workouts', 0)}")
                        st.write(f"**📊 Performance Score:** {client.get('performance_score', 0):.1f}/100")
                        st.write(f"**🔥 Current Streak:** {client.get('current_streak_days', 0)} days")
                    
                    st.divider()
                    
                    col_a, col_b = st.columns(2)
                    with col_a:
                        st.metric("Total Sessions", client.get('total_sessions', 0))
                    with col_b:
                        st.metric("Completed Sessions", client.get('completed_sessions', 0))
        else:
            st.info("No clients assigned yet")
    
    except Exception as e:
        st.error(f"Error loading clients: {str(e)}")


def show_schedule(trainer_id):
    """Display and manage trainer's schedule with edit/delete."""
    show_header("📅 My Schedule", "View and manage your training sessions")
    
    # Check if we're in edit mode
    if st.session_state.get('editing_session_id'):
        show_edit_session(trainer_id, st.session_state['editing_session_id'])
        return
    
    try:
        session_ops = SessionOperations()
        
        # Date filter
        col1, col2 = st.columns([2, 1])
        
        with col1:
            st.markdown("### Upcoming Sessions")
        
        with col2:
            days_ahead_str = st.selectbox("Show Next", ["7 Days", "14 Days", "30 Days"], index=1)
            days_ahead = int(days_ahead_str.split()[0])
        
        sessions = session_ops.get_trainer_sessions(trainer_id, days_ahead=days_ahead)
        
        if sessions and len(sessions) > 0:
            st.success(f"You have {len(sessions)} upcoming session{'s' if len(sessions) != 1 else ''}")
            st.divider()
            
            for session in sessions:
                with st.container():
                    col1, col2, col3, col4, col5 = st.columns([2, 2, 2, 1, 1])
                    
                    with col1:
                        st.write(f"**{session['session_type'].replace('_', ' ').title()}**")
                        st.caption(f"Location: {session['location']}")
                    
                    with col2:
                        st.write(f"📅 {session['session_date']}")
                        st.caption(f"🕒 {session['start_time']} - {session['end_time']}")
                    
                    with col3:
                        capacity_percent = (session['current_bookings'] / session['max_capacity']) * 100
                        st.write(f"👥 {session['current_bookings']}/{session['max_capacity']}")
                        st.progress(capacity_percent / 100)
                    
                    with col4:
                        if st.button("✏️", key=f"edit_{session['session_id']}", help="Edit session"):
                            st.session_state['editing_session_id'] = session['session_id']
                            st.rerun()
                    
                    with col5:
                        if st.button("🗑️", key=f"delete_{session['session_id']}", help="Cancel session", type="secondary"):
                            st.session_state[f'confirm_delete_{session["session_id"]}'] = True
                            st.rerun()
                    
                    # Delete confirmation
                    if st.session_state.get(f'confirm_delete_{session["session_id"]}', False):
                        st.warning("⚠️ Are you sure you want to cancel this session? All booked members will be notified.")
                        col_a, col_b = st.columns(2)
                        
                        with col_a:
                            if st.button("Yes, Cancel Session", key=f"yes_delete_{session['session_id']}", type="primary"):
                                try:
                                    # Get all booked members
                                    booked_members = session_ops.get_session_members(session['session_id'])
                                    
                                    # Cancel the session
                                    session_ops.cancel_session(session['session_id'])
                                    
                                    # Create notifications
                                    notif_ops = NotificationOperations()
                                    
                                    # Notify all booked members
                                    if booked_members:
                                        for member in booked_members:
                                            notif_ops.create_notification(
                                                user_id=member['user_id'],
                                                title='❌ Session Cancelled',
                                                message=f'Your booking for {session["session_type"].replace("_", " ").title()} on {session["session_date"]} at {session["start_time"]} has been cancelled by the trainer.',
                                                notification_type='booking'
                                            )
                                    
                                    # Notify admin
                                    notif_ops.create_notification(
                                        user_id=1,
                                        title='📅 Session Cancelled',
                                        message=f'Trainer {st.session_state.get("name")} cancelled session: {session["session_type"].replace("_", " ").title()} on {session["session_date"]}. {len(booked_members) if booked_members else 0} member(s) were notified.',
                                        notification_type='system'
                                    )
                                    
                                    st.session_state[f'confirm_delete_{session["session_id"]}'] = False
                                    st.success(f"✅ Session cancelled. {len(booked_members) if booked_members else 0} member(s) notified.")
                                    st.rerun()
                                
                                except Exception as e:
                                    st.error(f"Error cancelling session: {str(e)}")
                        
                        with col_b:
                            if st.button("No, Keep It", key=f"no_delete_{session['session_id']}"):
                                st.session_state[f'confirm_delete_{session["session_id"]}'] = False
                                st.rerun()
                    
                    st.divider()
        else:
            st.info("No upcoming sessions scheduled")
    
    except Exception as e:
        st.error(f"Error loading schedule: {str(e)}")


def show_edit_session(trainer_id, session_id):
    """Edit session details - COMPLETE FIXED VERSION."""
    st.subheader("✏️ Edit Session")
    
    try:
        session_ops = SessionOperations()
        session = session_ops.get_session_details(session_id)
        
        if not session:
            st.error("Session not found")
            st.session_state['editing_session_id'] = None
            return
        
        # Show current session info
        st.info(f"**Editing:** {session['session_type'].replace('_', ' ').title()} - {session['session_date']}")
        
        with st.form("edit_session_form"):
            st.markdown("### Session Details")
            
            col1, col2 = st.columns(2)
            
            with col1:
                # Date
                current_date = session['session_date']
                if isinstance(current_date, str):
                    current_date = datetime.strptime(current_date, "%Y-%m-%d").date()
                elif isinstance(current_date, datetime):
                    current_date = current_date.date()
                
                session_date = st.date_input(
                    "Session Date",
                    value=current_date,
                    min_value=date.today()
                )
                
                # Start time - Convert properly
                current_start = session['start_time']
                if isinstance(current_start, str):
                    try:
                        current_start = datetime.strptime(current_start, "%H:%M:%S").time()
                    except:
                        current_start = datetime.strptime(current_start, "%H:%M").time()
                elif isinstance(current_start, timedelta):
                    total_seconds = int(current_start.total_seconds())
                    hours = total_seconds // 3600
                    minutes = (total_seconds % 3600) // 60
                    current_start = datetime.strptime(f"{hours:02d}:{minutes:02d}", "%H:%M").time()
                
                start_time = st.time_input("Start Time", value=current_start)
            
            with col2:
                # End time - Convert properly
                current_end = session['end_time']
                if isinstance(current_end, str):
                    try:
                        current_end = datetime.strptime(current_end, "%H:%M:%S").time()
                    except:
                        current_end = datetime.strptime(current_end, "%H:%M").time()
                elif isinstance(current_end, timedelta):
                    total_seconds = int(current_end.total_seconds())
                    hours = total_seconds // 3600
                    minutes = (total_seconds % 3600) // 60
                    current_end = datetime.strptime(f"{hours:02d}:{minutes:02d}", "%H:%M").time()
                
                end_time = st.time_input("End Time", value=current_end)
                
                # Max capacity
                max_capacity = st.number_input(
                    "Max Capacity",
                    min_value=session['current_bookings'],
                    max_value=30,
                    value=session['max_capacity']
                )
            
            # Location
            location = st.text_input("Location", value=session['location'])
            
            st.divider()
            
            col_a, col_b = st.columns(2)
            
            with col_a:
                submit = st.form_submit_button("💾 Save Changes", type="primary", use_container_width=True)
            
            with col_b:
                cancel = st.form_submit_button("Cancel", use_container_width=True)
            
            if cancel:
                st.session_state['editing_session_id'] = None
                st.rerun()
            
            if submit:
                errors = []
                
                # Validate
                if start_time >= end_time:
                    errors.append("End time must be after start time")
                
                if not location or len(location) < 3:
                    errors.append("Location must be at least 3 characters")
                
                if errors:
                    for error in errors:
                        st.error(error)
                else:
                    try:
                        # Get booked members before update
                        booked_members = session_ops.get_session_members(session_id)
                        
                        # Update session
                        session_ops.update_session(
                            session_id,
                            session_date,
                            start_time,
                            end_time,
                            location,
                            max_capacity
                        )
                        
                        # Create notifications
                        notif_ops = NotificationOperations()
                        
                        # Notify the trainer (you) - ADDED THIS
                        notif_ops.create_notification(
                            user_id=get_user_id(),
                            title='✅ Session Updated Successfully',
                            message=f'You updated your session "{session["session_type"].replace("_", " ").title()}" scheduled for {session_date} at {start_time}. {len(booked_members) if booked_members else 0} member(s) were notified of the changes.',
                            notification_type='system'
                        )
                        
                        # Notify all booked members
                        if booked_members:
                            for member in booked_members:
                                notif_ops.create_notification(
                                    user_id=member['user_id'],
                                    title='📅 Session Updated',
                                    message=f'Your booked session "{session["session_type"].replace("_", " ").title()}" has been updated. New time: {session_date} at {start_time}, Location: {location}',
                                    notification_type='booking'
                                )
                        
                        # Notify admin
                        notif_ops.create_notification(
                            user_id=1,
                            title='📅 Session Modified',
                            message=f'Trainer {st.session_state.get("name")} updated session: {session["session_type"].replace("_", " ").title()}. {len(booked_members) if booked_members else 0} member(s) were notified.',
                            notification_type='system'
                        )
                        
                        st.session_state['editing_session_id'] = None
                        st.success(f"✅ Session updated! {len(booked_members) if booked_members else 0} member(s) notified. Check your notifications.")
                        st.balloons()
                        st.rerun()
                    
                    except Exception as e:
                        st.error(f"Failed to update session: {str(e)}")
                        import traceback
                        st.error(traceback.format_exc())
    
    except Exception as e:
        st.error(f"Error: {str(e)}")
        import traceback
        st.error(traceback.format_exc())

def show_workout_plans(trainer_id):
    """Display and manage trainer's workout plans with CRUD operations."""
    show_header("💪 Workout Plans", "Manage your training programs")
    
    # Show success messages for delete action
    if st.session_state.get('plan_deleted', False):
        member_count = st.session_state.get('plan_delete_count', 0)
        st.success(f"✅ Plan deleted. {member_count} member(s) notified. Check your notifications.")
        st.session_state['plan_deleted'] = False
        st.session_state['plan_delete_count'] = 0
    
    # Check if we're creating a new plan
    if st.session_state.get('creating_plan', False):
        show_create_plan(trainer_id)
        return
        
    # Check if we're editing a plan
    if st.session_state.get('editing_plan_id'):
        show_edit_plan(trainer_id, st.session_state['editing_plan_id'])
        return
    
    try:
        plan_ops = WorkoutPlanOperations()
        plans = plan_ops.get_trainer_workout_plans(trainer_id)
        
        # Create new plan button
        col1, col2 = st.columns([3, 1])
        
        with col1:
            st.markdown("### Your Workout Plans")
        
        with col2:
            if st.button("➕ Create Plan", type="primary", use_container_width=True):
                st.session_state['creating_plan'] = True
                st.rerun()
        
        st.divider()
        
        if plans and len(plans) > 0:
            st.success(f"You have created {len(plans)} workout plan{'s' if len(plans) != 1 else ''}")
            
            for plan in plans:
                with st.container():
                    col1, col2, col3, col4, col5 = st.columns([3, 1.5, 1.5, 0.7, 0.7])
                    
                    with col1:
                        st.write(f"### {plan['name']}")
                        st.caption(f"{plan['difficulty'].title()} • {plan['duration_weeks']} weeks • {plan['goal']}")
                    
                    with col2:
                        st.metric("Exercises", plan['total_exercises'])
                    
                    with col3:
                        st.metric("Members", plan['members_assigned'])
                    
                    with col4:
                        if st.button("✏️", key=f"edit_plan_{plan['plan_id']}", help="Edit plan"):
                            st.session_state['editing_plan_id'] = plan['plan_id']
                            st.rerun()
                    
                    with col5:
                        if st.button("🗑️", key=f"delete_plan_{plan['plan_id']}", help="Delete plan", type="secondary"):
                            st.session_state[f'confirm_delete_plan_{plan["plan_id"]}'] = True
                            st.rerun()
                    
                    # Show description in expander
                    with st.expander("View Details"):
                        st.write(f"**Description:** {plan['description']}")
                        if plan['is_active']:
                            st.success("✓ Active Plan")
                        else:
                            st.warning("⚠️ Inactive Plan")
                    
                    # Delete confirmation
                    if st.session_state.get(f'confirm_delete_plan_{plan["plan_id"]}', False):
                        st.warning("⚠️ Delete this workout plan? Members assigned to it will be notified.")
                        col_a, col_b = st.columns(2)
                        
                        with col_a:
                            if st.button("Yes, Delete", key=f"yes_delete_plan_{plan['plan_id']}", type="primary"):
                                try:
                                    # Get assigned members
                                    assigned_members = plan_ops.get_plan_members(plan['plan_id'])
                                    
                                    # Delete plan
                                    plan_ops.delete_plan(plan['plan_id'])
                                    
                                    # Get current user_id
                                    current_user_id = get_user_id()
                                    
                                    # Create notifications using direct database insert
                                    from core.database import get_db_connection
                                    
                                    connection = get_db_connection()
                                    cursor = connection.cursor()
                                    
                                    # Notification for trainer (you)
                                    cursor.execute("""
                                        INSERT INTO notification (user_id, title, message, notification_type, is_read, created_at)
                                        VALUES (%s, %s, %s, %s, FALSE, NOW())
                                    """, (
                                        current_user_id,
                                        '🗑️ Workout Plan Deleted',
                                        f'You deleted the workout plan "{plan["name"]}". {len(assigned_members) if assigned_members else 0} member(s) were notified.',
                                        'system'
                                    ))
                                    
                                    # Notifications for assigned members
                                    if assigned_members:
                                        for member in assigned_members:
                                            cursor.execute("""
                                                INSERT INTO notification (user_id, title, message, notification_type, is_read, created_at)
                                                VALUES (%s, %s, %s, %s, FALSE, NOW())
                                            """, (
                                                member['user_id'],
                                                '💪 Workout Plan Removed',
                                                f'The workout plan "{plan["name"]}" has been removed by your trainer.',
                                                'system'
                                            ))
                                    
                                    # Notification for admin
                                    cursor.execute("""
                                        INSERT INTO notification (user_id, title, message, notification_type, is_read, created_at)
                                        VALUES (%s, %s, %s, %s, FALSE, NOW())
                                    """, (
                                        1,
                                        '💪 Workout Plan Deleted',
                                        f'Trainer {st.session_state.get("name")} deleted workout plan: {plan["name"]}. {len(assigned_members) if assigned_members else 0} member(s) were affected.',
                                        'system'
                                    ))
                                    
                                    connection.commit()
                                    cursor.close()
                                    connection.close()
                                    
                                    # Clear confirmation and set success flag
                                    st.session_state[f'confirm_delete_plan_{plan["plan_id"]}'] = False
                                    st.session_state['plan_deleted'] = True
                                    st.session_state['plan_delete_count'] = len(assigned_members) if assigned_members else 0
                                    st.rerun()
                                
                                except Exception as e:
                                    st.error(f"Error deleting plan: {str(e)}")
                                    import traceback
                                    st.error(traceback.format_exc())
                        
                        with col_b:
                            if st.button("Cancel", key=f"no_delete_plan_{plan['plan_id']}"):
                                st.session_state[f'confirm_delete_plan_{plan["plan_id"]}'] = False
                                st.rerun()
                    
                    st.divider()
        else:
            st.info("You haven't created any workout plans yet")
    
    except Exception as e:
        st.error(f"Error loading workout plans: {str(e)}")


def show_create_plan(trainer_id):
    """Create new workout plan with notifications."""
    st.subheader("➕ Create Workout Plan")
    
    with st.form("create_plan_form"):
        name = st.text_input("Plan Name *", placeholder="e.g., Beginner Strength Builder")
        
        col1, col2 = st.columns(2)
        
        with col1:
            difficulty = st.selectbox(
                "Difficulty Level *",
                ['beginner', 'intermediate', 'advanced']
            )
        
        with col2:
            duration_weeks = st.number_input(
                "Duration (weeks) *",
                min_value=1,
                max_value=52,
                value=8
            )
        
        goal = st.text_input("Goal *", placeholder="e.g., Build muscle mass, Lose weight")
        
        description = st.text_area(
            "Description *",
            placeholder="Detailed description of the workout plan...",
            height=150
        )
        
        st.divider()
        
        col_a, col_b = st.columns(2)
        
        with col_a:
            submit = st.form_submit_button("✅ Create Plan", type="primary", use_container_width=True)
        
        with col_b:
            cancel = st.form_submit_button("Cancel", use_container_width=True)
        
        if cancel:
            st.session_state['creating_plan'] = False
            st.rerun()
        
        if submit:
            errors = []
            
            if not name or len(name) < 3:
                errors.append("Plan name must be at least 3 characters")
            
            if not goal or len(goal) < 3:
                errors.append("Goal must be at least 3 characters")
            
            if not description or len(description) < 20:
                errors.append("Description must be at least 20 characters")
            
            if errors:
                for error in errors:
                    st.error(error)
            else:
                try:
                    plan_ops = WorkoutPlanOperations()
                    
                    # Create the plan
                    plan_id = plan_ops.create_plan(
                        name=name,
                        description=description,
                        trainer_id=trainer_id,
                        difficulty=difficulty,
                        duration_weeks=duration_weeks,
                        goal=goal
                    )
                    
                    if plan_id:
                        # Get current user_id for notifications
                        current_user_id = get_user_id()
                        
                        # Create notifications using direct database insert
                        from core.database import get_db_connection
                        
                        connection = get_db_connection()
                        cursor = connection.cursor()
                        
                        # Notification for trainer (you)
                        cursor.execute("""
                            INSERT INTO notification (user_id, title, message, notification_type, is_read, created_at)
                            VALUES (%s, %s, %s, %s, FALSE, NOW())
                        """, (
                            current_user_id,
                            '✅ Workout Plan Created',
                            f'You successfully created the workout plan "{name}" ({difficulty}, {duration_weeks} weeks, Goal: {goal}). You can now assign members to this plan.',
                            'system'
                        ))
                        
                        # Notification for admin
                        cursor.execute("""
                            INSERT INTO notification (user_id, title, message, notification_type, is_read, created_at)
                            VALUES (%s, %s, %s, %s, FALSE, NOW())
                        """, (
                            1,
                            '💪 New Workout Plan Created',
                            f'Trainer {st.session_state.get("name")} created a new workout plan: "{name}" ({difficulty}, {duration_weeks} weeks)',
                            'system'
                        ))
                        
                        connection.commit()
                        cursor.close()
                        connection.close()
                        
                        # Set session state flags
                        st.session_state['creating_plan'] = False
                        st.session_state['plan_created'] = True
                        st.rerun()
                    else:
                        st.error("Failed to create workout plan")
                
                except Exception as e:
                    st.error(f"Error creating plan: {str(e)}")
                    import traceback
                    st.error(traceback.format_exc())
    
    # Show success message outside form
    if st.session_state.get('plan_created', False):
        st.success("✅ Workout plan created successfully! Check your notifications.")
        st.balloons()
        st.session_state['plan_created'] = False
        if st.button("← Back to Plans", type="primary"):
            st.rerun()


def show_edit_plan(trainer_id, plan_id):
    """Edit existing workout plan with notifications."""
    st.subheader("✏️ Edit Workout Plan")
    
    try:
        plan_ops = WorkoutPlanOperations()
        plan = plan_ops.get_plan_by_id(plan_id)
        
        if not plan:
            st.error("Plan not found")
            st.session_state['editing_plan_id'] = None
            return
        
        # Show current plan info
        st.info(f"**Editing:** {plan['name']}")
        
        with st.form("edit_plan_form"):
            name = st.text_input("Plan Name *", value=plan['name'])
            
            col1, col2 = st.columns(2)
            
            with col1:
                difficulty = st.selectbox(
                    "Difficulty Level *",
                    ['beginner', 'intermediate', 'advanced'],
                    index=['beginner', 'intermediate', 'advanced'].index(plan['difficulty'])
                )
            
            with col2:
                duration_weeks = st.number_input(
                    "Duration (weeks) *",
                    min_value=1,
                    max_value=52,
                    value=plan['duration_weeks']
                )
            
            goal = st.text_input("Goal *", value=plan['goal'])
            
            description = st.text_area(
                "Description *",
                value=plan['description'],
                height=150
            )
            
            st.divider()
            
            col_a, col_b = st.columns(2)
            
            with col_a:
                submit = st.form_submit_button("💾 Save Changes", type="primary", use_container_width=True)
            
            with col_b:
                cancel = st.form_submit_button("Cancel", use_container_width=True)
            
            if cancel:
                st.session_state['editing_plan_id'] = None
                st.rerun()
            
            if submit:
                errors = []
                
                if not name or len(name) < 3:
                    errors.append("Plan name must be at least 3 characters")
                
                if not goal or len(goal) < 3:
                    errors.append("Goal must be at least 3 characters")
                
                if not description or len(description) < 20:
                    errors.append("Description must be at least 20 characters")
                
                if errors:
                    for error in errors:
                        st.error(error)
                else:
                    try:
                        # Get assigned members before update
                        assigned_members = plan_ops.get_plan_members(plan_id)
                        
                        # Update the plan
                        plan_ops.update_plan(
                            plan_id=plan_id,
                            name=name,
                            description=description,
                            difficulty=difficulty,
                            duration_weeks=duration_weeks,
                            goal=goal
                        )
                        
                        # Get current user_id
                        current_user_id = get_user_id()
                        
                        # Create notifications using direct database insert
                        from core.database import get_db_connection
                        
                        connection = get_db_connection()
                        cursor = connection.cursor()
                        
                        # Notification for trainer (you)
                        cursor.execute("""
                            INSERT INTO notification (user_id, title, message, notification_type, is_read, created_at)
                            VALUES (%s, %s, %s, %s, FALSE, NOW())
                        """, (
                            current_user_id,
                            '✅ Workout Plan Updated',
                            f'You successfully updated the workout plan "{name}". {len(assigned_members) if assigned_members else 0} member(s) have been notified of the changes.',
                            'system'
                        ))
                        
                        # Notifications for assigned members
                        if assigned_members:
                            for member in assigned_members:
                                cursor.execute("""
                                    INSERT INTO notification (user_id, title, message, notification_type, is_read, created_at)
                                    VALUES (%s, %s, %s, %s, FALSE, NOW())
                                """, (
                                    member['user_id'],
                                    '💪 Workout Plan Updated',
                                    f'Your workout plan "{name}" has been updated by your trainer. Check the new details in your plan section.',
                                    'system'
                                ))
                        
                        # Notification for admin
                        cursor.execute("""
                            INSERT INTO notification (user_id, title, message, notification_type, is_read, created_at)
                            VALUES (%s, %s, %s, %s, FALSE, NOW())
                        """, (
                            1,
                            '💪 Workout Plan Modified',
                            f'Trainer {st.session_state.get("name")} updated workout plan: "{name}". {len(assigned_members) if assigned_members else 0} member(s) were notified.',
                            'system'
                        ))
                        
                        connection.commit()
                        cursor.close()
                        connection.close()
                        
                        # Set session state flags
                        st.session_state['editing_plan_id'] = None
                        st.session_state['plan_updated'] = True
                        st.session_state['plan_update_count'] = len(assigned_members) if assigned_members else 0
                        st.rerun()
                    
                    except Exception as e:
                        st.error(f"Failed to update plan: {str(e)}")
                        import traceback
                        st.error(traceback.format_exc())
    
    except Exception as e:
        st.error(f"Error: {str(e)}")
        import traceback
        st.error(traceback.format_exc())
    
    # Show success message outside form
    if st.session_state.get('plan_updated', False):
        member_count = st.session_state.get('plan_update_count', 0)
        st.success(f"✅ Plan updated! {member_count} member(s) notified. Check your notifications.")
        st.balloons()
        st.session_state['plan_updated'] = False
        st.session_state['plan_update_count'] = 0
        if st.button("← Back to Plans", type="primary"):
            st.rerun()


def show_notifications(user_id):
    """Display notifications section."""
    show_header("🔔 Notifications", "Stay updated with your activities")
    
    try:
        notif_ops = NotificationOperations()
        notifications = notif_ops.get_user_notifications(user_id, unread_only=False)
        
        if notifications and len(notifications) > 0:
            # Count unread
            unread_count = sum(1 for n in notifications if not n['is_read'])
            
            if unread_count > 0:
                st.info(f"You have {unread_count} unread notification{'s' if unread_count != 1 else ''}")
            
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