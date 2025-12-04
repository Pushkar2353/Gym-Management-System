-- ============================================
-- GYM MANAGEMENT SYSTEM - VIEWS
-- Database Views for Common Queries
-- ============================================

USE gym_management;

-- ============================================
-- MEMBER VIEWS
-- ============================================

-- Complete Member Information
CREATE OR REPLACE VIEW v_member_details AS
SELECT 
    m.member_id,
    m.user_id,
    CONCAT(m.first_name, ' ', m.last_name) AS full_name,
    m.first_name,
    m.last_name,
    u.email,
    m.phone,
    m.date_of_birth,
    TIMESTAMPDIFF(YEAR, m.date_of_birth, CURDATE()) AS age,
    m.membership_type,
    m.join_date,
    DATEDIFF(CURDATE(), m.join_date) AS days_as_member,
    m.status,
    m.emergency_contact_name,
    m.emergency_contact_phone,
    u.is_active,
    u.last_login,
    m.created_at
FROM member m
JOIN user u ON m.user_id = u.user_id;

-- Member Progress Summary
CREATE OR REPLACE VIEW v_member_progress_summary AS
SELECT 
    m.member_id,
    CONCAT(m.first_name, ' ', m.last_name) AS full_name,
    m.membership_type,
    COALESCE(p.total_workouts, 0) AS total_workouts,
    COALESCE(p.total_calories_burned, 0) AS total_calories_burned,
    COALESCE(p.current_streak_days, 0) AS current_streak,
    COALESCE(p.longest_streak_days, 0) AS longest_streak,
    p.last_workout_date,
    COALESCE(p.performance_score, 0) AS performance_score,
    CASE 
        WHEN COALESCE(p.performance_score, 0) >= 80 THEN 'Excellent'
        WHEN COALESCE(p.performance_score, 0) >= 60 THEN 'Good'
        WHEN COALESCE(p.performance_score, 0) >= 40 THEN 'Average'
        WHEN COALESCE(p.performance_score, 0) >= 20 THEN 'Below Average'
        ELSE 'Poor'
    END AS performance_category,
    COUNT(DISTINCT b.booking_id) AS total_bookings,
    SUM(CASE WHEN b.attended = TRUE THEN 1 ELSE 0 END) AS attended_sessions
FROM member m
LEFT JOIN member_progress p ON m.member_id = p.member_id
LEFT JOIN booking b ON m.member_id = b.member_id
WHERE m.status = 'active'
GROUP BY m.member_id, m.first_name, m.last_name, m.membership_type, 
         p.total_workouts, p.total_calories_burned, p.current_streak_days,
         p.longest_streak_days, p.last_workout_date, p.performance_score;

-- ============================================
-- TRAINER VIEWS
-- ============================================

-- Complete Trainer Information
CREATE OR REPLACE VIEW v_trainer_details AS
SELECT 
    t.trainer_id,
    t.user_id,
    CONCAT(t.first_name, ' ', t.last_name) AS full_name,
    t.first_name,
    t.last_name,
    u.email,
    t.phone,
    t.qualification,
    t.specialization,
    t.hire_date,
    DATEDIFF(CURDATE(), t.hire_date) AS days_employed,
    t.salary,
    t.status,
    u.is_active,
    u.last_login,
    COUNT(DISTINCT s.session_id) AS total_sessions,
    COUNT(DISTINCT CASE WHEN s.status = 'completed' THEN s.session_id END) AS completed_sessions,
    COUNT(DISTINCT wp.plan_id) AS total_workout_plans
FROM trainer t
JOIN user u ON t.user_id = u.user_id
LEFT JOIN session s ON t.trainer_id = s.trainer_id
LEFT JOIN workout_plan wp ON t.trainer_id = wp.created_by_trainer_id
GROUP BY t.trainer_id, t.user_id, t.first_name, t.last_name, u.email,
         t.phone, t.qualification, t.specialization, t.hire_date,
         t.salary, t.status, u.is_active, u.last_login;

-- Trainer Performance
CREATE OR REPLACE VIEW v_trainer_performance AS
SELECT 
    t.trainer_id,
    CONCAT(t.first_name, ' ', t.last_name) AS trainer_name,
    t.specialization,
    COUNT(DISTINCT s.session_id) AS total_sessions,
    COUNT(DISTINCT CASE WHEN s.status = 'completed' THEN s.session_id END) AS completed_sessions,
    COUNT(DISTINCT b.member_id) AS unique_clients,
    COUNT(DISTINCT b.booking_id) AS total_bookings,
    SUM(CASE WHEN b.attended = TRUE THEN 1 ELSE 0 END) AS attended_bookings,
    CASE 
        WHEN COUNT(b.booking_id) > 0 
        THEN ROUND((SUM(CASE WHEN b.attended = TRUE THEN 1 ELSE 0 END) / COUNT(b.booking_id)) * 100, 2)
        ELSE 0 
    END AS attendance_rate,
    COUNT(DISTINCT wp.plan_id) AS workout_plans_created
FROM trainer t
LEFT JOIN session s ON t.trainer_id = s.trainer_id
LEFT JOIN booking b ON s.session_id = b.session_id
LEFT JOIN workout_plan wp ON t.trainer_id = wp.created_by_trainer_id
WHERE t.status = 'active'
GROUP BY t.trainer_id, t.first_name, t.last_name, t.specialization;

-- ============================================
-- SESSION VIEWS
-- ============================================

-- Session Details with Trainer and Booking Info
CREATE OR REPLACE VIEW v_session_details AS
SELECT 
    s.session_id,
    s.session_type,
    s.session_date,
    s.start_time,
    s.end_time,
    CONCAT(s.session_date, ' ', s.start_time) AS session_datetime,
    s.location,
    s.max_capacity,
    s.current_bookings,
    (s.max_capacity - s.current_bookings) AS available_spots,
    CASE 
        WHEN s.current_bookings >= s.max_capacity THEN 'Full'
        WHEN s.current_bookings >= (s.max_capacity * 0.8) THEN 'Almost Full'
        ELSE 'Available'
    END AS availability_status,
    s.status,
    t.trainer_id,
    CONCAT(t.first_name, ' ', t.last_name) AS trainer_name,
    t.specialization AS trainer_specialization,
    s.created_at
FROM session s
JOIN trainer t ON s.trainer_id = t.trainer_id;

-- Upcoming Sessions
CREATE OR REPLACE VIEW v_upcoming_sessions AS
SELECT 
    s.session_id,
    s.session_type,
    s.session_date,
    s.start_time,
    s.end_time,
    s.location,
    s.max_capacity,
    s.current_bookings,
    (s.max_capacity - s.current_bookings) AS available_spots,
    CONCAT(t.first_name, ' ', t.last_name) AS trainer_name,
    t.specialization,
    s.status
FROM session s
JOIN trainer t ON s.trainer_id = t.trainer_id
WHERE s.session_date >= CURDATE()
  AND s.status IN ('scheduled', 'in_progress')
ORDER BY s.session_date, s.start_time;

-- ============================================
-- BOOKING VIEWS
-- ============================================

-- Booking Details
CREATE OR REPLACE VIEW v_booking_details AS
SELECT 
    b.booking_id,
    b.member_id,
    CONCAT(m.first_name, ' ', m.last_name) AS member_name,
    m.membership_type,
    b.session_id,
    s.session_type,
    s.session_date,
    s.start_time,
    s.end_time,
    s.location,
    CONCAT(t.first_name, ' ', t.last_name) AS trainer_name,
    b.booking_date,
    b.status AS booking_status,
    b.attended,
    b.payment_status,
    b.notes
FROM booking b
JOIN member m ON b.member_id = m.member_id
JOIN session s ON b.session_id = s.session_id
JOIN trainer t ON s.trainer_id = t.trainer_id;

-- Member Upcoming Bookings
CREATE OR REPLACE VIEW v_member_upcoming_bookings AS
SELECT 
    b.booking_id,
    b.member_id,
    CONCAT(m.first_name, ' ', m.last_name) AS member_name,
    s.session_id,
    s.session_type,
    s.session_date,
    s.start_time,
    s.end_time,
    s.location,
    CONCAT(t.first_name, ' ', t.last_name) AS trainer_name,
    b.status,
    b.payment_status
FROM booking b
JOIN member m ON b.member_id = m.member_id
JOIN session s ON b.session_id = s.session_id
JOIN trainer t ON s.trainer_id = t.trainer_id
WHERE s.session_date >= CURDATE()
  AND b.status = 'confirmed'
ORDER BY s.session_date, s.start_time;

-- ============================================
-- WORKOUT VIEWS
-- ============================================

-- Workout History with Exercise Details
CREATE OR REPLACE VIEW v_workout_history AS
SELECT 
    wl.log_id,
    wl.member_id,
    CONCAT(m.first_name, ' ', m.last_name) AS member_name,
    wl.exercise_id,
    e.name AS exercise_name,
    e.category AS exercise_category,
    e.muscle_group,
    wl.workout_date,
    wl.sets_completed,
    wl.reps_completed,
    wl.weight_used,
    wl.duration_minutes,
    wl.calories_burned,
    wl.notes,
    wl.created_at
FROM workout_log wl
JOIN member m ON wl.member_id = m.member_id
JOIN exercise e ON wl.exercise_id = e.exercise_id
ORDER BY wl.workout_date DESC, wl.created_at DESC;

-- Member Personal Bests
CREATE OR REPLACE VIEW v_member_personal_bests AS
SELECT 
    pb.pb_id,
    pb.member_id,
    CONCAT(m.first_name, ' ', m.last_name) AS member_name,
    pb.exercise_id,
    e.name AS exercise_name,
    e.category,
    pb.best_weight,
    pb.best_reps,
    pb.best_duration_minutes,
    pb.achieved_date
FROM exercise_personal_best pb
JOIN member m ON pb.member_id = m.member_id
JOIN exercise e ON pb.exercise_id = e.exercise_id
ORDER BY pb.achieved_date DESC;

-- ============================================
-- WORKOUT PLAN VIEWS
-- ============================================

-- Workout Plan Details
CREATE OR REPLACE VIEW v_workout_plan_details AS
SELECT 
    wp.plan_id,
    wp.name AS plan_name,
    wp.description,
    wp.difficulty,
    wp.duration_weeks,
    CONCAT(t.first_name, ' ', t.last_name) AS created_by_trainer,
    t.specialization AS trainer_specialization,
    wp.is_active,
    COUNT(DISTINCT wpe.exercise_id) AS total_exercises,
    COUNT(DISTINCT mwp.member_id) AS members_assigned,
    wp.created_at
FROM workout_plan wp
JOIN trainer t ON wp.created_by_trainer_id = t.trainer_id
LEFT JOIN workout_plan_exercise wpe ON wp.plan_id = wpe.plan_id
LEFT JOIN member_workout_plan mwp ON wp.plan_id = mwp.plan_id
GROUP BY wp.plan_id, wp.name, wp.description, wp.difficulty, 
         wp.duration_weeks, t.first_name, t.last_name, 
         t.specialization, wp.is_active, wp.created_at;

-- Member Assigned Workout Plans
CREATE OR REPLACE VIEW v_member_workout_plans AS
SELECT 
    mwp.assignment_id,
    mwp.member_id,
    CONCAT(m.first_name, ' ', m.last_name) AS member_name,
    wp.plan_id,
    wp.name AS plan_name,
    wp.description,
    wp.difficulty,
    wp.duration_weeks,
    CONCAT(t.first_name, ' ', t.last_name) AS trainer_name,
    mwp.assigned_date,
    mwp.start_date,
    mwp.end_date,
    mwp.status AS plan_status,
    COUNT(DISTINCT wpe.exercise_id) AS total_exercises
FROM member_workout_plan mwp
JOIN member m ON mwp.member_id = m.member_id
JOIN workout_plan wp ON mwp.plan_id = wp.plan_id
JOIN trainer t ON wp.created_by_trainer_id = t.trainer_id
LEFT JOIN workout_plan_exercise wpe ON wp.plan_id = wpe.plan_id
GROUP BY mwp.assignment_id, mwp.member_id, m.first_name, m.last_name,
         wp.plan_id, wp.name, wp.description, wp.difficulty, wp.duration_weeks,
         t.first_name, t.last_name, mwp.assigned_date, mwp.start_date,
         mwp.end_date, mwp.status;

-- ============================================
-- PAYMENT VIEWS
-- ============================================

-- Payment History
CREATE OR REPLACE VIEW v_payment_history AS
SELECT 
    p.payment_id,
    p.member_id,
    CONCAT(m.first_name, ' ', m.last_name) AS member_name,
    m.membership_type,
    p.amount,
    p.payment_date,
    p.payment_method,
    p.payment_type,
    p.status,
    p.transaction_reference,
    p.description
FROM payment p
JOIN member m ON p.member_id = m.member_id
ORDER BY p.payment_date DESC;

-- Revenue Summary by Membership Type
CREATE OR REPLACE VIEW v_revenue_by_membership AS
SELECT 
    m.membership_type,
    COUNT(DISTINCT p.member_id) AS total_members,
    COUNT(p.payment_id) AS total_transactions,
    SUM(p.amount) AS total_revenue,
    AVG(p.amount) AS average_payment,
    SUM(CASE WHEN p.status = 'completed' THEN p.amount ELSE 0 END) AS completed_revenue,
    SUM(CASE WHEN p.status = 'pending' THEN p.amount ELSE 0 END) AS pending_revenue
FROM payment p
JOIN member m ON p.member_id = m.member_id
GROUP BY m.membership_type;

-- ============================================
-- CONFLICT VIEWS
-- ============================================

-- Pending Conflicts
CREATE OR REPLACE VIEW v_pending_conflicts AS
SELECT 
    sc.conflict_id,
    sc.session_id_1,
    s1.session_date AS session_1_date,
    s1.start_time AS session_1_start,
    s1.end_time AS session_1_end,
    s1.session_type AS session_1_type,
    CONCAT(t1.first_name, ' ', t1.last_name) AS session_1_trainer,
    sc.session_id_2,
    s2.session_date AS session_2_date,
    s2.start_time AS session_2_start,
    s2.end_time AS session_2_end,
    s2.session_type AS session_2_type,
    CONCAT(t2.first_name, ' ', t2.last_name) AS session_2_trainer,
    sc.conflict_type,
    sc.severity,
    sc.detected_at,
    sc.status
FROM session_conflict sc
JOIN session s1 ON sc.session_id_1 = s1.session_id
JOIN session s2 ON sc.session_id_2 = s2.session_id
JOIN trainer t1 ON s1.trainer_id = t1.trainer_id
JOIN trainer t2 ON s2.trainer_id = t2.trainer_id
WHERE sc.status = 'pending'
ORDER BY sc.severity DESC, sc.detected_at DESC;

-- ============================================
-- NOTIFICATION VIEWS
-- ============================================

-- Unread Notifications
CREATE OR REPLACE VIEW v_unread_notifications AS
SELECT 
    n.notification_id,
    n.user_id,
    u.email,
    r.role_name,
    n.title,
    n.message,
    n.notification_type,
    n.created_at,
    TIMESTAMPDIFF(MINUTE, n.created_at, NOW()) AS minutes_ago
FROM notification n
JOIN user u ON n.user_id = u.user_id
JOIN role r ON u.role_id = r.role_id
WHERE n.is_read = FALSE
ORDER BY n.created_at DESC;

-- ============================================
-- DASHBOARD VIEWS
-- ============================================

-- Admin Dashboard Summary
CREATE OR REPLACE VIEW v_admin_dashboard_summary AS
SELECT 
    (SELECT COUNT(*) FROM member WHERE status = 'active') AS active_members,
    (SELECT COUNT(*) FROM member WHERE DATE(created_at) >= DATE_SUB(CURDATE(), INTERVAL 30 DAY)) AS new_members_this_month,
    (SELECT COUNT(*) FROM trainer WHERE status = 'active') AS active_trainers,
    (SELECT COUNT(*) FROM session WHERE session_date = CURDATE() AND status IN ('scheduled', 'in_progress')) AS sessions_today,
    (SELECT COUNT(*) FROM session WHERE session_date >= CURDATE() AND status = 'scheduled') AS upcoming_sessions,
    (SELECT COALESCE(SUM(amount), 0) FROM payment WHERE MONTH(payment_date) = MONTH(CURDATE()) AND YEAR(payment_date) = YEAR(CURDATE()) AND status = 'completed') AS revenue_this_month,
    (SELECT COUNT(*) FROM booking WHERE status = 'confirmed' AND session_id IN (SELECT session_id FROM session WHERE session_date >= CURDATE())) AS active_bookings,
    (SELECT COUNT(*) FROM session_conflict WHERE status = 'pending') AS pending_conflicts;

-- Member Activity Summary (Last 30 Days)
CREATE OR REPLACE VIEW v_member_activity_last_30_days AS
SELECT 
    m.member_id,
    CONCAT(m.first_name, ' ', m.last_name) AS member_name,
    m.membership_type,
    COUNT(DISTINCT wl.log_id) AS workouts_logged,
    COALESCE(SUM(wl.calories_burned), 0) AS total_calories,
    COUNT(DISTINCT b.booking_id) AS sessions_booked,
    SUM(CASE WHEN b.attended = TRUE THEN 1 ELSE 0 END) AS sessions_attended,
    COALESCE(p.performance_score, 0) AS performance_score
FROM member m
LEFT JOIN workout_log wl ON m.member_id = wl.member_id 
    AND wl.workout_date >= DATE_SUB(CURDATE(), INTERVAL 30 DAY)
LEFT JOIN booking b ON m.member_id = b.member_id
    AND b.booking_date >= DATE_SUB(CURDATE(), INTERVAL 30 DAY)
LEFT JOIN member_progress p ON m.member_id = p.member_id
WHERE m.status = 'active'
GROUP BY m.member_id, m.first_name, m.last_name, m.membership_type, p.performance_score;