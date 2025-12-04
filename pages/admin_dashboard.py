"""
Admin Dashboard
Complete control panel for gym administrators.
"""

import streamlit as st
from datetime import date, datetime, timedelta
from core.auth import get_user_id, logout
from shared.components import show_header
from features.member.operations import MemberOperations
from features.trainer.operations import TrainerOperations
from features.session.operations import SessionOperations
from features.workout_plan.operations import WorkoutPlanOperations
from features.payment.operations import PaymentOperations
from features.booking.operations import BookingOperations
from features.notification.operations import NotificationOperations
from core.utils import validate_phone, validate_email
from core.database import get_db_connection


def show():
    """Display admin dashboard."""
    
    # Initialize navigation state
    if 'admin_page' not in st.session_state:
        st.session_state['admin_page'] = 'overview'
    
    # Sidebar with navigation
    show_admin_sidebar()
    
    # Get admin user ID
    user_id = get_user_id()
    
    if not user_id:
        st.error("Admin information not found")
        return
    
    # Route to appropriate page
    page = st.session_state['admin_page']
    
    if page == 'overview':
        show_overview()
    elif page == 'members':
        show_members()
    elif page == 'trainers':
        show_trainers()
    elif page == 'sessions':
        show_sessions()
    elif page == 'workout_plans':
        show_workout_plans()
    elif page == 'payments':
        show_payments()
    elif page == 'bookings':
        show_bookings()
    elif page == 'notifications':
        show_notifications(user_id)


def show_admin_sidebar():
    """Display admin sidebar with navigation."""
    with st.sidebar:
        st.markdown(f"### 👨‍💼 {st.session_state.get('name', 'Admin')}")
        st.markdown(f"**Email:** {st.session_state.get('email', 'N/A')}")
        st.markdown("**Role:** Administrator")
        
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
        
        pages = [
            ("📊 Dashboard", "overview"),
            ("👥 Members", "members"),
            ("👨‍🏫 Trainers", "trainers"),
            ("📅 Sessions", "sessions"),
            ("💪 Workout Plans", "workout_plans"),
            ("💳 Payments", "payments"),
            ("📋 Bookings", "bookings"),
        ]
        
        for label, page_key in pages:
            if st.button(
                label, 
                use_container_width=True,
                type="primary" if st.session_state['admin_page'] == page_key else "secondary"
            ):
                st.session_state['admin_page'] = page_key
                st.rerun()
        
        # Notifications button with badge
        notification_label = f"🔔 Notifications ({unread_count})" if unread_count > 0 else "🔔 Notifications"
        
        if st.button(
            notification_label, 
            use_container_width=True,
            type="primary" if st.session_state['admin_page'] == 'notifications' else "secondary"
        ):
            st.session_state['admin_page'] = 'notifications'
            st.rerun()
        
        st.divider()
        
        # Logout button
        if st.button("🚪 Logout", use_container_width=True, type="secondary"):
            logout()
            st.rerun()


def show_overview():
    """Display admin overview with comprehensive stats."""
    
    # Custom CSS
    st.markdown("""
    <style>
    .admin-banner {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 2.5rem 2rem;
        border-radius: 12px;
        color: white;
        margin-bottom: 2rem;
    }
    .stat-card {
        background: white;
        padding: 1.5rem;
        border-radius: 10px;
        border-left: 4px solid #667eea;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
    }
    </style>
    """, unsafe_allow_html=True)
    
    # Banner
    st.markdown("""
    <div class="admin-banner">
        <h1 style='margin: 0; font-size: 2rem;'>👨‍💼 Admin Dashboard</h1>
        <p style='margin: 0.5rem 0 0 0; font-size: 1.1rem; opacity: 0.9;'>Complete system overview and management</p>
    </div>
    """, unsafe_allow_html=True)
    
    try:
        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)
        
        # Get comprehensive stats
        stats_query = """
        SELECT 
            (SELECT COUNT(*) FROM member WHERE status = 'active') AS total_members,
            (SELECT COUNT(*) FROM trainer WHERE status = 'active') AS total_trainers,
            (SELECT COUNT(*) FROM session WHERE status = 'scheduled') AS scheduled_sessions,
            (SELECT COUNT(*) FROM booking WHERE status = 'confirmed') AS active_bookings,
            (SELECT COUNT(*) FROM workout_plan WHERE is_active = TRUE) AS active_plans,
            (SELECT COALESCE(SUM(amount), 0) FROM payment WHERE MONTH(payment_date) = MONTH(CURDATE())) AS monthly_revenue,
            (SELECT COUNT(*) FROM payment WHERE MONTH(payment_date) = MONTH(CURDATE())) AS monthly_payments
        """
        
        cursor.execute(stats_query)
        stats = cursor.fetchone()
        
        cursor.close()
        connection.close()
        
        # Display stats in grid
        st.markdown("### 📊 System Statistics")
        
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("👥 Active Members", stats['total_members'])
            st.metric("👨‍🏫 Active Trainers", stats['total_trainers'])
        
        with col2:
            st.metric("📅 Scheduled Sessions", stats['scheduled_sessions'])
            st.metric("📋 Active Bookings", stats['active_bookings'])
        
        with col3:
            st.metric("💪 Active Plans", stats['active_plans'])
            st.metric("💰 Monthly Revenue", f"${stats['monthly_revenue']:.2f}")
        
        with col4:
            st.metric("💳 Monthly Payments", stats['monthly_payments'])
        
        st.divider()
        
        # Quick actions
        st.markdown("### ⚡ Quick Actions")
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            if st.button("➕ Add Member", use_container_width=True, type="primary"):
                st.session_state['admin_page'] = 'members'
                st.session_state['show_add_member'] = True
                st.rerun()
        
        with col2:
            if st.button("➕ Add Trainer", use_container_width=True):
                st.session_state['admin_page'] = 'trainers'
                st.session_state['show_add_trainer'] = True
                st.rerun()
        
        with col3:
            if st.button("➕ Create Session", use_container_width=True):
                st.session_state['admin_page'] = 'sessions'
                st.session_state['show_add_session'] = True
                st.rerun()
        
        st.divider()
        
        # Recent activities
        st.markdown("### 📝 Recent Activities (Last 10)")
        
        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)
        
        # Get recent notifications for admin
        cursor.execute("""
            SELECT title, message, created_at
            FROM notification
            WHERE user_id = 1
            ORDER BY created_at DESC
            LIMIT 10
        """)
        
        recent_activities = cursor.fetchall()
        
        cursor.close()
        connection.close()
        
        if recent_activities:
            for activity in recent_activities:
                with st.expander(f"{activity['title']} - {activity['created_at']}"):
                    st.write(activity['message'])
        else:
            st.info("No recent activities")
    
    except Exception as e:
        st.error(f"Error loading dashboard: {str(e)}")
        import traceback
        st.error(traceback.format_exc())


def show_members():
    """Manage gym members - CRUD operations."""
    show_header("👥 Member Management", "View and manage all gym members")
    
    # Check if adding new member
    if st.session_state.get('show_add_member', False):
        show_add_member()
        return
    
    # Check if editing member
    if st.session_state.get('editing_member_id'):
        show_edit_member(st.session_state['editing_member_id'])
        return
    
    try:
        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)
        
        # Add member button
        col1, col2 = st.columns([3, 1])
        
        with col1:
            st.markdown("### All Members")
        
        with col2:
            if st.button("➕ Add Member", type="primary", use_container_width=True):
                st.session_state['show_add_member'] = True
                st.rerun()
        
        # Get all members
        cursor.execute("""
            SELECT 
                m.member_id,
                CONCAT(m.first_name, ' ', m.last_name) AS full_name,
                u.email,
                m.phone,
                m.membership_type,
                m.join_date,
                m.status,
                DATEDIFF(CURDATE(), m.join_date) AS days_member
            FROM member m
            JOIN user u ON m.user_id = u.user_id
            ORDER BY m.join_date DESC
        """)
        
        members = cursor.fetchall()
        
        cursor.close()
        connection.close()
        
        if members:
            st.success(f"Total Members: {len(members)}")
            
            # Search filter
            search = st.text_input("🔍 Search members", placeholder="Search by name or email...")
            
            filtered_members = members
            if search:
                filtered_members = [m for m in members if 
                                   search.lower() in m['full_name'].lower() or 
                                   search.lower() in m['email'].lower()]
            
            st.divider()
            
            # Display members
            for member in filtered_members:
                with st.container():
                    col1, col2, col3, col4, col5 = st.columns([3, 2, 2, 1, 1])
                    
                    with col1:
                        st.write(f"**{member['full_name']}**")
                        st.caption(f"📧 {member['email']}")
                    
                    with col2:
                        st.write(f"📱 {member['phone']}")
                        st.caption(f"Membership: {member['membership_type'].upper()}")
                    
                    with col3:
                        st.write(f"📅 Joined: {member['join_date']}")
                        st.caption(f"{member['days_member']} days ago")
                    
                    with col4:
                        status_color = "🟢" if member['status'] == 'active' else "🔴"
                        st.write(f"{status_color} {member['status'].title()}")
                    
                    with col5:
                        if st.button("✏️", key=f"edit_member_{member['member_id']}", help="Edit"):
                            st.session_state['editing_member_id'] = member['member_id']
                            st.rerun()
                    
                    st.divider()
        else:
            st.info("No members found")
    
    except Exception as e:
        st.error(f"Error loading members: {str(e)}")


def show_add_member():
    """Add new member form."""
    st.subheader("➕ Add New Member")
    
    with st.form("add_member_form"):
        col1, col2 = st.columns(2)
        
        with col1:
            first_name = st.text_input("First Name *")
            email = st.text_input("Email *")
            phone = st.text_input("Phone *", placeholder="10-digit number")
            membership_type = st.selectbox("Membership Type *", ['basic', 'premium', 'vip'])
        
        with col2:
            last_name = st.text_input("Last Name *")
            password = st.text_input("Password *", type="password")
            date_of_birth = st.date_input("Date of Birth *", max_value=date.today())
            join_date = st.date_input("Join Date", value=date.today())
        
        st.divider()
        
        col_a, col_b = st.columns(2)
        
        with col_a:
            submit = st.form_submit_button("✅ Add Member", type="primary", use_container_width=True)
        
        with col_b:
            cancel = st.form_submit_button("Cancel", use_container_width=True)
        
        if cancel:
            st.session_state['show_add_member'] = False
            st.rerun()
        
        if submit:
            errors = []
            
            # Validation
            if not first_name or len(first_name) < 2:
                errors.append("First name must be at least 2 characters")
            
            if not last_name or len(last_name) < 2:
                errors.append("Last name must be at least 2 characters")
            
            is_valid_email, email_result = validate_email(email)
            if not is_valid_email:
                errors.append(email_result)
            
            is_valid_phone, phone_result = validate_phone(phone)
            if not is_valid_phone:
                errors.append(phone_result)
            else:
                phone = phone_result
            
            if not password or len(password) < 8:
                errors.append("Password must be at least 8 characters")
            
            age = (date.today() - date_of_birth).days // 365
            if age < 18:
                errors.append("Member must be at least 18 years old")
            
            if errors:
                for error in errors:
                    st.error(error)
            else:
                try:
                    from core.auth import hash_password
                    
                    connection = get_db_connection()
                    cursor = connection.cursor()
                    
                    # Create user account
                    hashed_password = hash_password(password)
                    cursor.execute("""
                        INSERT INTO user (email, password, role)
                        VALUES (%s, %s, 'member')
                    """, (email, hashed_password))
                    
                    user_id = cursor.lastrowid
                    
                    # Create member record
                    cursor.execute("""
                        INSERT INTO member (user_id, first_name, last_name, phone, date_of_birth, membership_type, join_date, status)
                        VALUES (%s, %s, %s, %s, %s, %s, %s, 'active')
                    """, (user_id, first_name, last_name, phone, date_of_birth, membership_type, join_date))
                    
                    member_id = cursor.lastrowid
                    
                    # Create notification for new member
                    cursor.execute("""
                        INSERT INTO notification (user_id, title, message, notification_type, is_read, created_at)
                        VALUES (%s, %s, %s, 'system', FALSE, NOW())
                    """, (
                        user_id,
                        '🎉 Welcome to Our Gym!',
                        f'Welcome {first_name}! Your account has been created. You can now book sessions and track your progress.'
                    ))
                    
                    # Create notification for admin
                    cursor.execute("""
                        INSERT INTO notification (user_id, title, message, notification_type, is_read, created_at)
                        VALUES (1, '👥 New Member Added', %s, 'system', FALSE, NOW())
                    """, (f'New member {first_name} {last_name} added with {membership_type} membership (ID: {member_id})',))
                    
                    connection.commit()
                    cursor.close()
                    connection.close()
                    
                    st.session_state['show_add_member'] = False
                    st.session_state['member_added'] = True
                    st.session_state['member_added_name'] = f"{first_name} {last_name}"
                    st.rerun()
                
                except Exception as e:
                    st.error(f"Error adding member: {str(e)}")
                    import traceback
                    st.error(traceback.format_exc())
    
    # Success message outside form
    if st.session_state.get('member_added', False):
        member_name = st.session_state.get('member_added_name', 'Member')
        st.success(f"✅ {member_name} added successfully!")
        st.balloons()
        st.session_state['member_added'] = False
        st.session_state['member_added_name'] = ''
        if st.button("← Back to Members", type="primary"):
            st.rerun()


def show_edit_member(member_id):
    """Edit existing member."""
    st.subheader("✏️ Edit Member")
    
    try:
        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)
        
        # Get member details
        cursor.execute("""
            SELECT 
                m.*,
                u.email
            FROM member m
            JOIN user u ON m.user_id = u.user_id
            WHERE m.member_id = %s
        """, (member_id,))
        
        member = cursor.fetchone()
        
        cursor.close()
        connection.close()
        
        if not member:
            st.error("Member not found")
            st.session_state['editing_member_id'] = None
            return
        
        st.info(f"**Editing:** {member['first_name']} {member['last_name']}")
        
        with st.form("edit_member_form"):
            col1, col2 = st.columns(2)
            
            with col1:
                first_name = st.text_input("First Name *", value=member['first_name'])
                phone = st.text_input("Phone *", value=member['phone'])
                membership_type = st.selectbox(
                    "Membership Type *", 
                    ['basic', 'premium', 'vip'],
                    index=['basic', 'premium', 'vip'].index(member['membership_type'])
                )
            
            with col2:
                last_name = st.text_input("Last Name *", value=member['last_name'])
                status = st.selectbox("Status", ['active', 'inactive'], 
                                     index=0 if member['status'] == 'active' else 1)
                
                current_dob = member['date_of_birth']
                if isinstance(current_dob, str):
                    current_dob = datetime.strptime(current_dob, "%Y-%m-%d").date()
                
                date_of_birth = st.date_input("Date of Birth *", value=current_dob)
            
            st.divider()
            
            col_a, col_b = st.columns(2)
            
            with col_a:
                submit = st.form_submit_button("💾 Save Changes", type="primary", use_container_width=True)
            
            with col_b:
                cancel = st.form_submit_button("Cancel", use_container_width=True)
            
            if cancel:
                st.session_state['editing_member_id'] = None
                st.rerun()
            
            if submit:
                errors = []
                
                # Validation
                if not first_name or len(first_name) < 2:
                    errors.append("First name must be at least 2 characters")
                
                if not last_name or len(last_name) < 2:
                    errors.append("Last name must be at least 2 characters")
                
                is_valid_phone, phone_result = validate_phone(phone)
                if not is_valid_phone:
                    errors.append(phone_result)
                else:
                    phone = phone_result
                
                if errors:
                    for error in errors:
                        st.error(error)
                else:
                    try:
                        connection = get_db_connection()
                        cursor = connection.cursor()
                        
                        # Update member
                        cursor.execute("""
                            UPDATE member
                            SET first_name = %s,
                                last_name = %s,
                                phone = %s,
                                date_of_birth = %s,
                                membership_type = %s,
                                status = %s
                            WHERE member_id = %s
                        """, (first_name, last_name, phone, date_of_birth, membership_type, status, member_id))
                        
                        # Notify member
                        cursor.execute("""
                            INSERT INTO notification (user_id, title, message, notification_type, is_read, created_at)
                            VALUES (%s, '✅ Profile Updated', 'Your profile information has been updated by an administrator.', 'system', FALSE, NOW())
                        """, (member['user_id'],))
                        
                        # Notify admin
                        cursor.execute("""
                            INSERT INTO notification (user_id, title, message, notification_type, is_read, created_at)
                            VALUES (1, '👥 Member Updated', %s, 'system', FALSE, NOW())
                        """, (f'Member {first_name} {last_name} (ID: {member_id}) information updated.',))
                        
                        connection.commit()
                        cursor.close()
                        connection.close()
                        
                        st.session_state['editing_member_id'] = None
                        st.session_state['member_updated'] = True
                        st.rerun()
                    
                    except Exception as e:
                        st.error(f"Error updating member: {str(e)}")
    
    except Exception as e:
        st.error(f"Error: {str(e)}")
    
    # Success message
    if st.session_state.get('member_updated', False):
        st.success("✅ Member updated successfully!")
        st.balloons()
        st.session_state['member_updated'] = False
        if st.button("← Back to Members", type="primary"):
            st.rerun()


def show_trainers():
    """Manage gym trainers - CRUD operations."""
    show_header("👨‍🏫 Trainer Management", "View and manage all gym trainers")
    
    # Check if adding new trainer
    if st.session_state.get('show_add_trainer', False):
        show_add_trainer()
        return
    
    # Check if editing trainer
    if st.session_state.get('editing_trainer_id'):
        show_edit_trainer(st.session_state['editing_trainer_id'])
        return
    
    try:
        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)
        
        # Add trainer button
        col1, col2 = st.columns([3, 1])
        
        with col1:
            st.markdown("### All Trainers")
        
        with col2:
            if st.button("➕ Add Trainer", type="primary", use_container_width=True):
                st.session_state['show_add_trainer'] = True
                st.rerun()
        
        # Get all trainers
        cursor.execute("""
            SELECT 
                t.trainer_id,
                CONCAT(t.first_name, ' ', t.last_name) AS full_name,
                u.email,
                t.phone,
                t.specialization,
                t.hire_date,
                t.status,
                DATEDIFF(CURDATE(), t.hire_date) AS days_employed,
                COUNT(DISTINCT s.session_id) AS total_sessions
            FROM trainer t
            JOIN user u ON t.user_id = u.user_id
            LEFT JOIN session s ON t.trainer_id = s.trainer_id
            GROUP BY t.trainer_id, t.first_name, t.last_name, u.email, t.phone, 
                     t.specialization, t.hire_date, t.status
            ORDER BY t.hire_date DESC
        """)
        
        trainers = cursor.fetchall()
        
        cursor.close()
        connection.close()
        
        if trainers:
            st.success(f"Total Trainers: {len(trainers)}")
            
            # Search filter
            search = st.text_input("🔍 Search trainers", placeholder="Search by name or specialization...")
            
            filtered_trainers = trainers
            if search:
                filtered_trainers = [t for t in trainers if 
                                    search.lower() in t['full_name'].lower() or 
                                    search.lower() in t['specialization'].lower()]
            
            st.divider()
            
            # Display trainers
            for trainer in filtered_trainers:
                with st.container():
                    col1, col2, col3, col4, col5 = st.columns([3, 2, 2, 1, 1])
                    
                    with col1:
                        st.write(f"**{trainer['full_name']}**")
                        st.caption(f"📧 {trainer['email']}")
                    
                    with col2:
                        st.write(f"💪 {trainer['specialization']}")
                        st.caption(f"📱 {trainer['phone']}")
                    
                    with col3:
                        st.write(f"📅 Hired: {trainer['hire_date']}")
                        st.caption(f"📊 Sessions: {trainer['total_sessions']}")
                    
                    with col4:
                        status_color = "🟢" if trainer['status'] == 'active' else "🔴"
                        st.write(f"{status_color} {trainer['status'].title()}")
                    
                    with col5:
                        if st.button("✏️", key=f"edit_trainer_{trainer['trainer_id']}", help="Edit"):
                            st.session_state['editing_trainer_id'] = trainer['trainer_id']
                            st.rerun()
                    
                    st.divider()
        else:
            st.info("No trainers found")
    
    except Exception as e:
        st.error(f"Error loading trainers: {str(e)}")


def show_add_trainer():
    """Add new trainer form."""
    st.subheader("➕ Add New Trainer")
    
    with st.form("add_trainer_form"):
        col1, col2 = st.columns(2)
        
        with col1:
            first_name = st.text_input("First Name *")
            email = st.text_input("Email *")
            phone = st.text_input("Phone *", placeholder="10-digit number")
            specialization = st.selectbox("Specialization *", [
                'Strength Training', 'Cardio', 'Yoga', 'CrossFit', 
                'Pilates', 'HIIT', 'Personal Training', 'Nutrition', 'Sports Training'
            ])
        
        with col2:
            last_name = st.text_input("Last Name *")
            password = st.text_input("Password *", type="password")
            hire_date = st.date_input("Hire Date", value=date.today())
            qualification = st.text_area("Qualification *", placeholder="Certifications and qualifications", height=100)
        
        st.divider()
        
        col_a, col_b = st.columns(2)
        
        with col_a:
            submit = st.form_submit_button("✅ Add Trainer", type="primary", use_container_width=True)
        
        with col_b:
            cancel = st.form_submit_button("Cancel", use_container_width=True)
        
        if cancel:
            st.session_state['show_add_trainer'] = False
            st.rerun()
        
        if submit:
            errors = []
            
            # Validation
            if not first_name or len(first_name) < 2:
                errors.append("First name must be at least 2 characters")
            
            if not last_name or len(last_name) < 2:
                errors.append("Last name must be at least 2 characters")
            
            is_valid_email, email_result = validate_email(email)
            if not is_valid_email:
                errors.append(email_result)
            
            is_valid_phone, phone_result = validate_phone(phone)
            if not is_valid_phone:
                errors.append(phone_result)
            else:
                phone = phone_result
            
            if not password or len(password) < 8:
                errors.append("Password must be at least 8 characters")
            
            if not qualification or len(qualification) < 10:
                errors.append("Qualification must be at least 10 characters")
            
            if errors:
                for error in errors:
                    st.error(error)
            else:
                try:
                    from core.auth import hash_password
                    
                    connection = get_db_connection()
                    cursor = connection.cursor()
                    
                    # Create user account
                    hashed_password = hash_password(password)
                    cursor.execute("""
                        INSERT INTO user (email, password, role)
                        VALUES (%s, %s, 'trainer')
                    """, (email, hashed_password))
                    
                    user_id = cursor.lastrowid
                    
                    # Create trainer record
                    cursor.execute("""
                        INSERT INTO trainer (user_id, first_name, last_name, phone, specialization, qualification, hire_date, status)
                        VALUES (%s, %s, %s, %s, %s, %s, %s, 'active')
                    """, (user_id, first_name, last_name, phone, specialization, qualification, hire_date))
                    
                    trainer_id = cursor.lastrowid
                    
                    # Notify new trainer
                    cursor.execute("""
                        INSERT INTO notification (user_id, title, message, notification_type, is_read, created_at)
                        VALUES (%s, %s, %s, 'system', FALSE, NOW())
                    """, (
                        user_id,
                        '🎉 Welcome to Our Team!',
                        f'Welcome {first_name}! Your trainer account has been created. You can now manage sessions and create workout plans.'
                    ))
                    
                    # Notify admin
                    cursor.execute("""
                        INSERT INTO notification (user_id, title, message, notification_type, is_read, created_at)
                        VALUES (1, '👨‍🏫 New Trainer Added', %s, 'system', FALSE, NOW())
                    """, (f'New trainer {first_name} {last_name} added - {specialization} specialist (ID: {trainer_id})',))
                    
                    connection.commit()
                    cursor.close()
                    connection.close()
                    
                    st.session_state['show_add_trainer'] = False
                    st.session_state['trainer_added'] = True
                    st.session_state['trainer_added_name'] = f"{first_name} {last_name}"
                    st.rerun()
                
                except Exception as e:
                    st.error(f"Error adding trainer: {str(e)}")
                    import traceback
                    st.error(traceback.format_exc())
    
    # Success message
    if st.session_state.get('trainer_added', False):
        trainer_name = st.session_state.get('trainer_added_name', 'Trainer')
        st.success(f"✅ {trainer_name} added successfully!")
        st.balloons()
        st.session_state['trainer_added'] = False
        st.session_state['trainer_added_name'] = ''
        if st.button("← Back to Trainers", type="primary"):
            st.rerun()


def show_edit_trainer(trainer_id):
    """Edit existing trainer."""
    st.subheader("✏️ Edit Trainer")
    
    try:
        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)
        
        # Get trainer details
        cursor.execute("""
            SELECT 
                t.*,
                u.email
            FROM trainer t
            JOIN user u ON t.user_id = u.user_id
            WHERE t.trainer_id = %s
        """, (trainer_id,))
        
        trainer = cursor.fetchone()
        
        cursor.close()
        connection.close()
        
        if not trainer:
            st.error("Trainer not found")
            st.session_state['editing_trainer_id'] = None
            return
        
        st.info(f"**Editing:** {trainer['first_name']} {trainer['last_name']}")
        
        with st.form("edit_trainer_form"):
            col1, col2 = st.columns(2)
            
            with col1:
                first_name = st.text_input("First Name *", value=trainer['first_name'])
                phone = st.text_input("Phone *", value=trainer['phone'])
                specialization = st.selectbox("Specialization *", [
                    'Strength Training', 'Cardio', 'Yoga', 'CrossFit', 
                    'Pilates', 'HIIT', 'Personal Training', 'Nutrition', 'Sports Training'
                ], index=['Strength Training', 'Cardio', 'Yoga', 'CrossFit', 
                         'Pilates', 'HIIT', 'Personal Training', 'Nutrition', 'Sports Training'].index(trainer['specialization'])
                    if trainer['specialization'] in ['Strength Training', 'Cardio', 'Yoga', 'CrossFit', 'Pilates', 'HIIT', 'Personal Training', 'Nutrition', 'Sports Training']
                    else 0)
            
            with col2:
                last_name = st.text_input("Last Name *", value=trainer['last_name'])
                status = st.selectbox("Status", ['active', 'inactive'], 
                                     index=0 if trainer['status'] == 'active' else 1)
                qualification = st.text_area("Qualification *", value=trainer['qualification'], height=100)
            
            st.divider()
            
            col_a, col_b = st.columns(2)
            
            with col_a:
                submit = st.form_submit_button("💾 Save Changes", type="primary", use_container_width=True)
            
            with col_b:
                cancel = st.form_submit_button("Cancel", use_container_width=True)
            
            if cancel:
                st.session_state['editing_trainer_id'] = None
                st.rerun()
            
            if submit:
                errors = []
                
                # Validation
                if not first_name or len(first_name) < 2:
                    errors.append("First name must be at least 2 characters")
                
                if not last_name or len(last_name) < 2:
                    errors.append("Last name must be at least 2 characters")
                
                is_valid_phone, phone_result = validate_phone(phone)
                if not is_valid_phone:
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
                        connection = get_db_connection()
                        cursor = connection.cursor()
                        
                        # Update trainer
                        cursor.execute("""
                            UPDATE trainer
                            SET first_name = %s,
                                last_name = %s,
                                phone = %s,
                                specialization = %s,
                                qualification = %s,
                                status = %s
                            WHERE trainer_id = %s
                        """, (first_name, last_name, phone, specialization, qualification, status, trainer_id))
                        
                        # Notify trainer
                        cursor.execute("""
                            INSERT INTO notification (user_id, title, message, notification_type, is_read, created_at)
                            VALUES (%s, '✅ Profile Updated', 'Your profile information has been updated by an administrator.', 'system', FALSE, NOW())
                        """, (trainer['user_id'],))
                        
                        # Notify admin
                        cursor.execute("""
                            INSERT INTO notification (user_id, title, message, notification_type, is_read, created_at)
                            VALUES (1, '👨‍🏫 Trainer Updated', %s, 'system', FALSE, NOW())
                        """, (f'Trainer {first_name} {last_name} (ID: {trainer_id}) information updated.',))
                        
                        connection.commit()
                        cursor.close()
                        connection.close()
                        
                        st.session_state['editing_trainer_id'] = None
                        st.session_state['trainer_updated'] = True
                        st.rerun()
                    
                    except Exception as e:
                        st.error(f"Error updating trainer: {str(e)}")
    
    except Exception as e:
        st.error(f"Error: {str(e)}")
    
    # Success message
    if st.session_state.get('trainer_updated', False):
        st.success("✅ Trainer updated successfully!")
        st.balloons()
        st.session_state['trainer_updated'] = False
        if st.button("← Back to Trainers", type="primary"):
            st.rerun()

def show_sessions():
    """Manage training sessions - CRUD operations."""
    show_header("📅 Session Management", "View and manage all training sessions")
    
    # Check if adding new session
    if st.session_state.get('show_add_session', False):
        show_add_session()
        return
    
    # Check if editing session
    if st.session_state.get('editing_session_id'):
        show_edit_session_admin(st.session_state['editing_session_id'])
        return
    
    try:
        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)
        
        # Add session button
        col1, col2 = st.columns([3, 1])
        
        with col1:
            st.markdown("### All Sessions")
        
        with col2:
            if st.button("➕ Create Session", type="primary", use_container_width=True):
                st.session_state['show_add_session'] = True
                st.rerun()
        
        # Date filter
        filter_col1, filter_col2 = st.columns(2)
        
        with filter_col1:
            date_filter = st.selectbox("Filter by", ["Upcoming", "Past", "Today", "All"])
        
        with filter_col2:
            status_filter = st.selectbox("Status", ["All", "Scheduled", "Completed", "Cancelled"])
        
        # Build query based on filters
        query = """
            SELECT 
                s.session_id,
                s.session_type,
                s.session_date,
                s.start_time,
                s.end_time,
                s.location,
                s.max_capacity,
                s.current_bookings,
                s.status,
                CONCAT(t.first_name, ' ', t.last_name) AS trainer_name,
                t.trainer_id
            FROM session s
            JOIN trainer t ON s.trainer_id = t.trainer_id
            WHERE 1=1
        """
        
        if date_filter == "Upcoming":
            query += " AND s.session_date >= CURDATE()"
        elif date_filter == "Past":
            query += " AND s.session_date < CURDATE()"
        elif date_filter == "Today":
            query += " AND s.session_date = CURDATE()"
        
        if status_filter != "All":
            query += f" AND s.status = '{status_filter.lower()}'"
        
        query += " ORDER BY s.session_date DESC, s.start_time DESC"
        
        cursor.execute(query)
        sessions = cursor.fetchall()
        
        cursor.close()
        connection.close()
        
        if sessions:
            st.success(f"Total Sessions: {len(sessions)}")
            st.divider()
            
            # Display sessions
            for session in sessions:
                with st.container():
                    col1, col2, col3, col4, col5, col6 = st.columns([2, 2, 2, 1.5, 1, 1])
                    
                    with col1:
                        st.write(f"**{session['session_type'].replace('_', ' ').title()}**")
                        st.caption(f"👨‍🏫 {session['trainer_name']}")
                    
                    with col2:
                        st.write(f"📅 {session['session_date']}")
                        st.caption(f"🕒 {session['start_time']} - {session['end_time']}")
                    
                    with col3:
                        st.write(f"📍 {session['location']}")
                        capacity_percent = (session['current_bookings'] / session['max_capacity']) * 100
                        st.caption(f"👥 {session['current_bookings']}/{session['max_capacity']}")
                    
                    with col4:
                        if session['status'] == 'scheduled':
                            st.success("✓ Scheduled")
                        elif session['status'] == 'completed':
                            st.info("✓ Completed")
                        else:
                            st.warning("✗ Cancelled")
                    
                    with col5:
                        if st.button("✏️", key=f"edit_session_{session['session_id']}", help="Edit"):
                            st.session_state['editing_session_id'] = session['session_id']
                            st.rerun()
                    
                    with col6:
                        if st.button("🗑️", key=f"delete_session_{session['session_id']}", help="Cancel"):
                            st.session_state[f'confirm_delete_session_{session["session_id"]}'] = True
                            st.rerun()
                    
                    # Delete confirmation
                    if st.session_state.get(f'confirm_delete_session_{session["session_id"]}', False):
                        st.warning("⚠️ Cancel this session? All booked members will be notified.")
                        col_a, col_b = st.columns(2)
                        
                        with col_a:
                            if st.button("Yes, Cancel", key=f"yes_delete_session_{session['session_id']}", type="primary"):
                                try:
                                    session_ops = SessionOperations()
                                    
                                    # Get booked members
                                    booked_members = session_ops.get_session_members(session['session_id'])
                                    
                                    # Cancel session
                                    session_ops.cancel_session(session['session_id'])
                                    
                                    # Notify all booked members
                                    connection = get_db_connection()
                                    cursor = connection.cursor()
                                    
                                    if booked_members:
                                        for member in booked_members:
                                            cursor.execute("""
                                                INSERT INTO notification (user_id, title, message, notification_type, is_read, created_at)
                                                VALUES (%s, '❌ Session Cancelled', %s, 'booking', FALSE, NOW())
                                            """, (
                                                member['user_id'],
                                                f'Your booking for {session["session_type"].replace("_", " ").title()} on {session["session_date"]} has been cancelled by administration.'
                                            ))
                                    
                                    # Notify trainer
                                    cursor.execute("""
                                        INSERT INTO notification (user_id, title, message, notification_type, is_read, created_at)
                                        VALUES ((SELECT user_id FROM trainer WHERE trainer_id = %s), '📅 Session Cancelled', %s, 'system', FALSE, NOW())
                                    """, (
                                        session['trainer_id'],
                                        f'Your session {session["session_type"].replace("_", " ").title()} on {session["session_date"]} has been cancelled by administration.'
                                    ))
                                    
                                    # Notify admin
                                    cursor.execute("""
                                        INSERT INTO notification (user_id, title, message, notification_type, is_read, created_at)
                                        VALUES (1, '📅 Session Cancelled', %s, 'system', FALSE, NOW())
                                    """, (f'Session cancelled: {session["session_type"].replace("_", " ").title()} on {session["session_date"]}. {len(booked_members) if booked_members else 0} members notified.',))
                                    
                                    # NEW: Notify all waitlist members that session is cancelled
                                    cursor.execute("""
                                        SELECT m.user_id
                                        FROM session_waitlist w
                                        JOIN member m ON w.member_id = m.member_id
                                        WHERE w.session_id = %s AND w.status = 'waiting'
                                    """, (session['session_id'],))
                                    
                                    waitlist_members = cursor.fetchall()
                                    
                                    for wm in waitlist_members:
                                        cursor.execute("""
                                            INSERT INTO notification (user_id, title, message, notification_type, is_read, created_at)
                                            VALUES (%s, '❌ Waitlisted Session Cancelled', %s, 'booking', FALSE, NOW())
                                        """, (
                                            wm['user_id'],
                                            f'The session you were waitlisted for ({session["session_type"].replace("_", " ").title()} on {session["session_date"]}) has been cancelled.'
                                        ))
                                    
                                    # Remove waitlist entries
                                    cursor.execute("""
                                        DELETE FROM session_waitlist WHERE session_id = %s
                                    """, (session['session_id'],))
                                    
                                    connection.commit()
                                    cursor.close()
                                    connection.close()
                                    
                                    st.session_state[f'confirm_delete_session_{session["session_id"]}'] = False
                                    st.rerun()
                                
                                except Exception as e:
                                    st.error(f"Error: {str(e)}")
                        
                        with col_b:
                            if st.button("No", key=f"no_delete_session_{session['session_id']}"):
                                st.session_state[f'confirm_delete_session_{session["session_id"]}'] = False
                                st.rerun()
                    
                    st.divider()
        else:
            st.info("No sessions found")
    
    except Exception as e:
        st.error(f"Error loading sessions: {str(e)}")


def show_add_session():
    """Add new session form."""
    st.subheader("➕ Create New Session")
    
    try:
        # Get active trainers
        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)
        
        cursor.execute("""
            SELECT trainer_id, CONCAT(first_name, ' ', last_name, ' (', specialization, ')') AS trainer_name
            FROM trainer
            WHERE status = 'active'
            ORDER BY first_name
        """)
        
        trainers = cursor.fetchall()
        
        cursor.close()
        connection.close()
        
        if not trainers:
            st.error("No active trainers available. Please add trainers first.")
            if st.button("← Back"):
                st.session_state['show_add_session'] = False
                st.rerun()
            return
        
        with st.form("add_session_form"):
            col1, col2 = st.columns(2)
            
            with col1:
                session_type = st.selectbox("Session Type *", [
                    'yoga', 'pilates', 'zumba', 'spinning', 'crossfit',
                    'hiit', 'strength_training', 'cardio', 'personal_training'
                ])
                
                session_date = st.date_input("Session Date *", min_value=date.today())
                
                start_time = st.time_input("Start Time *", value=datetime.strptime("09:00", "%H:%M").time())
            
            with col2:
                trainer_options = {t['trainer_name']: t['trainer_id'] for t in trainers}
                selected_trainer = st.selectbox("Trainer *", list(trainer_options.keys()))
                
                end_time = st.time_input("End Time *", value=datetime.strptime("10:00", "%H:%M").time())
                
                max_capacity = st.number_input("Max Capacity *", min_value=1, max_value=30, value=15)
            
            location = st.text_input("Location *", placeholder="e.g., Studio A, Gym Floor, Outdoor")
            
            st.divider()
            
            col_a, col_b = st.columns(2)
            
            with col_a:
                submit = st.form_submit_button("✅ Create Session", type="primary", use_container_width=True)
            
            with col_b:
                cancel = st.form_submit_button("Cancel", use_container_width=True)
            
            if cancel:
                st.session_state['show_add_session'] = False
                st.rerun()
            
            if submit:
                errors = []
                
                # Validation
                if start_time >= end_time:
                    errors.append("End time must be after start time")
                
                if not location or len(location) < 3:
                    errors.append("Location must be at least 3 characters")
                
                if errors:
                    for error in errors:
                        st.error(error)
                else:
                    try:
                        trainer_id = trainer_options[selected_trainer]
                        
                        session_ops = SessionOperations()
                        session_ops.create_session(
                            trainer_id=trainer_id,
                            session_type=session_type,
                            session_date=session_date,
                            start_time=start_time,
                            end_time=end_time,
                            location=location,
                            max_capacity=max_capacity
                        )
                        
                        # Notify trainer
                        connection = get_db_connection()
                        cursor = connection.cursor()
                        
                        cursor.execute("""
                            INSERT INTO notification (user_id, title, message, notification_type, is_read, created_at)
                            VALUES (
                                (SELECT user_id FROM trainer WHERE trainer_id = %s),
                                '📅 New Session Assigned',
                                %s,
                                'system',
                                FALSE,
                                NOW()
                            )
                        """, (
                            trainer_id,
                            f'You have been assigned a new session: {session_type.replace("_", " ").title()} on {session_date} at {start_time}'
                        ))
                        
                        # Notify admin
                        cursor.execute("""
                            INSERT INTO notification (user_id, title, message, notification_type, is_read, created_at)
                            VALUES (1, '📅 New Session Created', %s, 'system', FALSE, NOW())
                        """, (f'New session created: {session_type.replace("_", " ").title()} on {session_date} with {selected_trainer}',))
                        
                        connection.commit()
                        cursor.close()
                        connection.close()
                        
                        st.session_state['show_add_session'] = False
                        st.session_state['session_added'] = True
                        st.rerun()
                    
                    except Exception as e:
                        st.error(f"Error creating session: {str(e)}")
                        import traceback
                        st.error(traceback.format_exc())
    
    except Exception as e:
        st.error(f"Error: {str(e)}")
    
    # Success message
    if st.session_state.get('session_added', False):
        st.success("✅ Session created successfully!")
        st.balloons()
        st.session_state['session_added'] = False
        if st.button("← Back to Sessions", type="primary"):
            st.rerun()


def show_edit_session_admin(session_id):
    """Edit session as admin."""
    st.subheader("✏️ Edit Session")
    
    try:
        session_ops = SessionOperations()
        session = session_ops.get_session_details(session_id)
        
        if not session:
            st.error("Session not found")
            st.session_state['editing_session_id'] = None
            return
        
        st.info(f"**Editing:** {session['session_type'].replace('_', ' ').title()} - {session['session_date']}")
        
        with st.form("edit_session_admin_form"):
            col1, col2 = st.columns(2)
            
            with col1:
                # Date
                current_date = session['session_date']
                if isinstance(current_date, str):
                    current_date = datetime.strptime(current_date, "%Y-%m-%d").date()
                elif isinstance(current_date, datetime):
                    current_date = current_date.date()
                
                session_date = st.date_input("Session Date", value=current_date, min_value=date.today())
                
                # Start time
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
                # End time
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
                
                max_capacity = st.number_input(
                    "Max Capacity",
                    min_value=session['current_bookings'],
                    max_value=30,
                    value=session['max_capacity']
                )
            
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
                
                if start_time >= end_time:
                    errors.append("End time must be after start time")
                
                if not location or len(location) < 3:
                    errors.append("Location must be at least 3 characters")
                
                if errors:
                    for error in errors:
                        st.error(error)
                else:
                    try:
                        # Get booked members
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
                        
                        # Notifications
                        connection = get_db_connection()
                        cursor = connection.cursor()
                        
                        # Notify trainer
                        cursor.execute("""
                            INSERT INTO notification (user_id, title, message, notification_type, is_read, created_at)
                            VALUES (
                                (SELECT user_id FROM trainer WHERE trainer_id = %s),
                                '📅 Session Updated',
                                %s,
                                'system',
                                FALSE,
                                NOW()
                            )
                        """, (
                            session['trainer_id'],
                            f'Your session {session["session_type"].replace("_", " ").title()} has been updated by administration. New time: {session_date} at {start_time}'
                        ))
                        
                        # Notify booked members
                        if booked_members:
                            for member in booked_members:
                                cursor.execute("""
                                    INSERT INTO notification (user_id, title, message, notification_type, is_read, created_at)
                                    VALUES (%s, '📅 Session Updated', %s, 'booking', FALSE, NOW())
                                """, (
                                    member['user_id'],
                                    f'Your booked session {session["session_type"].replace("_", " ").title()} has been updated. New time: {session_date} at {start_time}, Location: {location}'
                                ))
                        
                        # Notify admin
                        cursor.execute("""
                            INSERT INTO notification (user_id, title, message, notification_type, is_read, created_at)
                            VALUES (1, '📅 Session Modified', %s, 'system', FALSE, NOW())
                        """, (f'Session updated: {session["session_type"].replace("_", " ").title()} on {session_date}. {len(booked_members) if booked_members else 0} member(s) notified.',))
                        
                        connection.commit()
                        cursor.close()
                        connection.close()
                        
                        st.session_state['editing_session_id'] = None
                        st.session_state['session_updated'] = True
                        st.rerun()
                    
                    except Exception as e:
                        st.error(f"Error updating session: {str(e)}")
    
    except Exception as e:
        st.error(f"Error: {str(e)}")
    
    # Success message
    if st.session_state.get('session_updated', False):
        st.success("✅ Session updated successfully!")
        st.balloons()
        st.session_state['session_updated'] = False
        if st.button("← Back to Sessions", type="primary"):
            st.rerun()


def show_workout_plans():
    """Manage all workout plans - view and activate/deactivate."""
    show_header("💪 Workout Plans", "View all workout plans created by trainers")
    
    try:
        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)
        
        # Get all workout plans
        cursor.execute("""
            SELECT 
                wp.plan_id,
                wp.name,
                wp.description,
                wp.difficulty,
                wp.duration_weeks,
                wp.goal,
                wp.is_active,
                wp.created_date,
                CONCAT(t.first_name, ' ', t.last_name) AS trainer_name,
                t.trainer_id,
                COUNT(DISTINCT wpe.exercise_id) AS total_exercises,
                COUNT(DISTINCT mwp.member_id) AS members_assigned
            FROM workout_plan wp
            JOIN trainer t ON wp.created_by_trainer_id = t.trainer_id
            LEFT JOIN workout_plan_exercise wpe ON wp.plan_id = wpe.plan_id
            LEFT JOIN member_workout_plan mwp ON wp.plan_id = mwp.plan_id
            GROUP BY wp.plan_id, wp.name, wp.description, wp.difficulty, 
                     wp.duration_weeks, wp.goal, wp.is_active, wp.created_date,
                     t.first_name, t.last_name, t.trainer_id
            ORDER BY wp.created_date DESC
        """)
        
        plans = cursor.fetchall()
        
        cursor.close()
        connection.close()
        
        if plans:
            st.success(f"Total Workout Plans: {len(plans)}")
            
            # Filter options
            col1, col2 = st.columns(2)
            
            with col1:
                status_filter = st.selectbox("Status", ["All", "Active", "Inactive"])
            
            with col2:
                difficulty_filter = st.selectbox("Difficulty", ["All", "Beginner", "Intermediate", "Advanced"])
            
            # Apply filters
            filtered_plans = plans
            if status_filter != "All":
                filtered_plans = [p for p in filtered_plans if 
                                (p['is_active'] == 1 and status_filter == "Active") or 
                                (p['is_active'] == 0 and status_filter == "Inactive")]
            
            if difficulty_filter != "All":
                filtered_plans = [p for p in filtered_plans if 
                                p['difficulty'].lower() == difficulty_filter.lower()]
            
            st.divider()
            
            # Display plans
            for plan in filtered_plans:
                with st.container():
                    col1, col2, col3, col4 = st.columns([3, 2, 2, 1])
                    
                    with col1:
                        st.write(f"### {plan['name']}")
                        st.caption(f"👨‍🏫 Trainer: {plan['trainer_name']}")
                    
                    with col2:
                        st.metric("Difficulty", plan['difficulty'].title())
                        st.caption(f"🎯 Goal: {plan['goal']}")
                    
                    with col3:
                        st.metric("Duration", f"{plan['duration_weeks']} weeks")
                        st.caption(f"💪 {plan['total_exercises']} exercises")
                    
                    with col4:
                        st.metric("Members", plan['members_assigned'])
                        if plan['is_active']:
                            st.success("✓ Active")
                        else:
                            st.warning("✗ Inactive")
                    
                    # Show description in expander
                    with st.expander("📋 View Details"):
                        st.write(f"**Description:** {plan['description']}")
                        st.write(f"**Created:** {plan['created_date']}")
                        
                        # Option to deactivate/activate
                        if plan['is_active']:
                            if st.button(f"🚫 Deactivate Plan", key=f"deactivate_{plan['plan_id']}"):
                                try:
                                    connection = get_db_connection()
                                    cursor = connection.cursor()
                                    
                                    # Deactivate plan
                                    cursor.execute("""
                                        UPDATE workout_plan SET is_active = FALSE WHERE plan_id = %s
                                    """, (plan['plan_id'],))
                                    
                                    # Notify trainer
                                    cursor.execute("""
                                        INSERT INTO notification (user_id, title, message, notification_type, is_read, created_at)
                                        VALUES (
                                            (SELECT user_id FROM trainer WHERE trainer_id = %s),
                                            '⚠️ Workout Plan Deactivated',
                                            %s,
                                            'system',
                                            FALSE,
                                            NOW()
                                        )
                                    """, (plan['trainer_id'], f'Your workout plan "{plan["name"]}" has been deactivated by administration.'))
                                    
                                    # Notify admin
                                    cursor.execute("""
                                        INSERT INTO notification (user_id, title, message, notification_type, is_read, created_at)
                                        VALUES (1, '💪 Plan Deactivated', %s, 'system', FALSE, NOW())
                                    """, (f'Workout plan "{plan["name"]}" by {plan["trainer_name"]} has been deactivated.',))
                                    
                                    connection.commit()
                                    cursor.close()
                                    connection.close()
                                    
                                    st.rerun()
                                
                                except Exception as e:
                                    st.error(f"Error: {str(e)}")
                        else:
                            if st.button(f"✅ Activate Plan", key=f"activate_{plan['plan_id']}"):
                                try:
                                    connection = get_db_connection()
                                    cursor = connection.cursor()
                                    
                                    # Activate plan
                                    cursor.execute("""
                                        UPDATE workout_plan SET is_active = TRUE WHERE plan_id = %s
                                    """, (plan['plan_id'],))
                                    
                                    # Notify trainer
                                    cursor.execute("""
                                        INSERT INTO notification (user_id, title, message, notification_type, is_read, created_at)
                                        VALUES (
                                            (SELECT user_id FROM trainer WHERE trainer_id = %s),
                                            '✅ Workout Plan Activated',
                                            %s,
                                            'system',
                                            FALSE,
                                            NOW()
                                        )
                                    """, (plan['trainer_id'], f'Your workout plan "{plan["name"]}" has been activated by administration.'))
                                    
                                    # Notify admin
                                    cursor.execute("""
                                        INSERT INTO notification (user_id, title, message, notification_type, is_read, created_at)
                                        VALUES (1, '💪 Plan Activated', %s, 'system', FALSE, NOW())
                                    """, (f'Workout plan "{plan["name"]}" by {plan["trainer_name"]} has been activated.',))
                                    
                                    connection.commit()
                                    cursor.close()
                                    connection.close()
                                    
                                    st.rerun()
                                
                                except Exception as e:
                                    st.error(f"Error: {str(e)}")
                    
                    st.divider()
        else:
            st.info("No workout plans found")
    
    except Exception as e:
        st.error(f"Error loading workout plans: {str(e)}")


def show_payments():
    """View all payment records."""
    show_header("💳 Payment Management", "View all payment transactions")
    
    try:
        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)
        
        # Date filter
        col1, col2, col3 = st.columns(3)
        
        with col1:
            time_filter = st.selectbox("Time Period", ["This Month", "Last Month", "Last 3 Months", "All Time"])
        
        with col2:
            payment_type_filter = st.selectbox("Payment Type", ["All", "Membership", "Session", "Other"])
        
        with col3:
            status_filter = st.selectbox("Status", ["All", "Completed", "Pending", "Failed", "Refunded"])
        
        # Build query with CORRECT column name: transaction_reference
        query = """
            SELECT 
                p.payment_id,
                p.member_id,
                CONCAT(m.first_name, ' ', m.last_name) AS member_name,
                p.amount,
                p.payment_date,
                p.payment_method,
                p.payment_type,
                p.status,
                p.transaction_reference,
                p.description
            FROM payment p
            JOIN member m ON p.member_id = m.member_id
            WHERE 1=1
        """
        
        if time_filter == "This Month":
            query += " AND MONTH(p.payment_date) = MONTH(CURDATE()) AND YEAR(p.payment_date) = YEAR(CURDATE())"
        elif time_filter == "Last Month":
            query += " AND MONTH(p.payment_date) = MONTH(DATE_SUB(CURDATE(), INTERVAL 1 MONTH)) AND YEAR(p.payment_date) = YEAR(DATE_SUB(CURDATE(), INTERVAL 1 MONTH))"
        elif time_filter == "Last 3 Months":
            query += " AND p.payment_date >= DATE_SUB(CURDATE(), INTERVAL 3 MONTH)"
        
        if payment_type_filter != "All":
            query += f" AND p.payment_type = '{payment_type_filter.lower()}'"
        
        if status_filter != "All":
            query += f" AND p.status = '{status_filter.lower()}'"
        
        query += " ORDER BY p.payment_date DESC"
        
        cursor.execute(query)
        payments = cursor.fetchall()
        
        # Calculate totals
        if payments:
            total_amount = sum(p['amount'] for p in payments)
            completed_amount = sum(p['amount'] for p in payments if p['status'] == 'completed')
            pending_amount = sum(p['amount'] for p in payments if p['status'] == 'pending')
        else:
            total_amount = 0
            completed_amount = 0
            pending_amount = 0
        
        cursor.close()
        connection.close()
        
        # Display summary
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("Total Payments", len(payments))
        
        with col2:
            st.metric("Total Amount", f"${total_amount:.2f}")
        
        with col3:
            st.metric("Completed", f"${completed_amount:.2f}")
        
        with col4:
            st.metric("Pending", f"${pending_amount:.2f}")
        
        st.divider()
        
        if payments:
            # Display payments
            for payment in payments:
                with st.container():
                    col1, col2, col3, col4, col5 = st.columns([2, 2, 1.5, 1.5, 1])
                    
                    with col1:
                        st.write(f"**{payment['member_name']}**")
                        st.caption(f"Member ID: {payment['member_id']}")
                    
                    with col2:
                        st.write(f"💳 ${payment['amount']:.2f}")
                        st.caption(f"{payment['payment_type'].title() if payment['payment_type'] else 'N/A'}")
                    
                    with col3:
                        st.write(f"📅 {payment['payment_date']}")
                        st.caption(f"{payment['payment_method'].replace('_', ' ').title()}")
                    
                    with col4:
                        if payment['status'] == 'completed':
                            st.success("✓ Completed")
                        elif payment['status'] == 'pending':
                            st.warning("⏳ Pending")
                        elif payment['status'] == 'refunded':
                            st.info("↩️ Refunded")
                        else:
                            st.error("✗ Failed")
                    
                    with col5:
                        with st.popover("ℹ️"):
                            st.write(f"**Payment ID:** {payment['payment_id']}")
                            if payment.get('transaction_reference'):
                                st.write(f"**Transaction:** {payment['transaction_reference']}")
                            else:
                                st.write("**Transaction:** N/A")
                            if payment.get('description'):
                                st.write(f"**Description:** {payment['description']}")
                            else:
                                st.write("**Description:** N/A")
                    
                    st.divider()
        else:
            st.info("No payments found")
    
    except Exception as e:
        st.error(f"Error loading payments: {str(e)}")
        import traceback
        st.error(traceback.format_exc())

def show_bookings():
    """View all bookings."""
    show_header("📋 Booking Management", "View all session bookings")
    
    try:
        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)
        
        # Filter options
        col1, col2, col3 = st.columns(3)
        
        with col1:
            time_filter = st.selectbox("Time Period", ["Upcoming", "Past", "Today", "All"])
        
        with col2:
            status_filter = st.selectbox("Status", ["All", "Confirmed", "Cancelled", "Completed"])
        
        with col3:
            search = st.text_input("Search Member", placeholder="Member name...")
        
        # Build query
        query = """
            SELECT 
                b.booking_id,
                b.session_id,
                b.member_id,
                CONCAT(m.first_name, ' ', m.last_name) AS member_name,
                s.session_type,
                s.session_date,
                s.start_time,
                s.end_time,
                s.location,
                CONCAT(t.first_name, ' ', t.last_name) AS trainer_name,
                b.booking_date,
                b.status,
                b.notes
            FROM booking b
            JOIN member m ON b.member_id = m.member_id
            JOIN session s ON b.session_id = s.session_id
            JOIN trainer t ON s.trainer_id = t.trainer_id
            WHERE 1=1
        """
        
        if time_filter == "Upcoming":
            query += " AND s.session_date >= CURDATE()"
        elif time_filter == "Past":
            query += " AND s.session_date < CURDATE()"
        elif time_filter == "Today":
            query += " AND s.session_date = CURDATE()"
        
        if status_filter != "All":
            query += f" AND b.status = '{status_filter.lower()}'"
        
        query += " ORDER BY s.session_date DESC, s.start_time DESC"
        
        cursor.execute(query)
        bookings = cursor.fetchall()
        
        cursor.close()
        connection.close()
        
        # Apply search filter
        if search:
            bookings = [b for b in bookings if search.lower() in b['member_name'].lower()]
        
        if bookings:
            st.success(f"Total Bookings: {len(bookings)}")
            st.divider()
            
            # Display bookings
            for booking in bookings:
                with st.container():
                    col1, col2, col3, col4, col5 = st.columns([2, 2, 2, 1.5, 1])
                    
                    with col1:
                        st.write(f"**{booking['member_name']}**")
                        st.caption(f"Member ID: {booking['member_id']}")
                    
                    with col2:
                        st.write(f"💪 {booking['session_type'].replace('_', ' ').title()}")
                        st.caption(f"👨‍🏫 {booking['trainer_name']}")
                    
                    with col3:
                        st.write(f"📅 {booking['session_date']}")
                        st.caption(f"🕒 {booking['start_time']} - {booking['end_time']}")
                    
                    with col4:
                        st.write(f"📍 {booking['location']}")
                        st.caption(f"Booked: {booking['booking_date']}")
                    
                    with col5:
                        if booking['status'] == 'confirmed':
                            st.success("✓ Confirmed")
                        elif booking['status'] == 'completed':
                            st.info("✓ Completed")
                        else:
                            st.warning("✗ Cancelled")
                    
                    if booking['notes']:
                        with st.expander("📝 Notes"):
                            st.write(booking['notes'])
                    
                    st.divider()
        else:
            st.info("No bookings found")
    
    except Exception as e:
        st.error(f"Error loading bookings: {str(e)}")


def show_notifications(user_id):
    """Display admin notifications."""
    show_header("🔔 Notifications", "System-wide notifications and alerts")
    
    try:
        notif_ops = NotificationOperations()
        notifications = notif_ops.get_user_notifications(user_id, unread_only=False)
        
        if notifications and len(notifications) > 0:
            # Count unread
            unread_count = sum(1 for n in notifications if not n['is_read'])
            
            # Filter options
            col1, col2 = st.columns(2)
            
            with col1:
                if unread_count > 0:
                    st.info(f"You have {unread_count} unread notification{'s' if unread_count != 1 else ''}")
                else:
                    st.success("All caught up! No unread notifications.")
            
            with col2:
                filter_option = st.selectbox("Filter", ["All", "Unread", "Read"])
            
            # Apply filter
            filtered_notifications = notifications
            if filter_option == "Unread":
                filtered_notifications = [n for n in notifications if not n['is_read']]
            elif filter_option == "Read":
                filtered_notifications = [n for n in notifications if n['is_read']]
            
            # Mark all as read button
            if unread_count > 0:
                if st.button("✓ Mark All as Read", type="primary"):
                    try:
                        connection = get_db_connection()
                        cursor = connection.cursor()
                        
                        cursor.execute("""
                            UPDATE notification
                            SET is_read = TRUE
                            WHERE user_id = %s AND is_read = FALSE
                        """, (user_id,))
                        
                        connection.commit()
                        cursor.close()
                        connection.close()
                        
                        st.rerun()
                    
                    except Exception as e:
                        st.error(f"Error: {str(e)}")
            
            st.divider()
            
            # Display notifications
            for notif in filtered_notifications:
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