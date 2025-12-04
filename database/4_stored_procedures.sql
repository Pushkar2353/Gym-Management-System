-- ============================================
-- GYM MANAGEMENT SYSTEM - STORED PROCEDURES
-- Business Logic and Data Operations
-- ============================================

USE gym_management;

-- ============================================
-- MEMBER PROCEDURES
-- ============================================

-- Get member by ID
DELIMITER //
CREATE PROCEDURE sp_get_member_by_id(
    IN p_member_id INT
)
BEGIN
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
        m.status,
        m.emergency_contact_name,
        m.emergency_contact_phone
    FROM member m
    JOIN user u ON m.user_id = u.user_id
    WHERE m.member_id = p_member_id;
END//
DELIMITER ;

-- Get all members with optional status filter
DELIMITER //
CREATE PROCEDURE sp_get_all_members(
    IN p_status VARCHAR(20)
)
BEGIN
    IF p_status IS NULL OR p_status = '' THEN
        SELECT * FROM v_member_details
        ORDER BY member_id DESC;
    ELSE
        SELECT * FROM v_member_details
        WHERE status = p_status
        ORDER BY member_id DESC;
    END IF;
END//
DELIMITER ;

-- Search members by name or email
DELIMITER //
CREATE PROCEDURE sp_search_members(
    IN p_search_term VARCHAR(100)
)
BEGIN
    SELECT * FROM v_member_details
    WHERE full_name LIKE CONCAT('%', p_search_term, '%')
       OR email LIKE CONCAT('%', p_search_term, '%')
       OR phone LIKE CONCAT('%', p_search_term, '%')
    ORDER BY member_id DESC;
END//
DELIMITER ;

-- Update member profile
DELIMITER //
CREATE PROCEDURE sp_update_member_profile(
    IN p_member_id INT,
    IN p_phone VARCHAR(20),
    IN p_emergency_contact_name VARCHAR(100),
    IN p_emergency_contact_phone VARCHAR(20)
)
BEGIN
    UPDATE member
    SET 
        phone = COALESCE(p_phone, phone),
        emergency_contact_name = p_emergency_contact_name,
        emergency_contact_phone = p_emergency_contact_phone
    WHERE member_id = p_member_id;
    
    SELECT ROW_COUNT() AS affected_rows;
END//
DELIMITER ;

-- Update member status
DELIMITER //
CREATE PROCEDURE sp_update_member_status(
    IN p_member_id INT,
    IN p_status VARCHAR(20)
)
BEGIN
    UPDATE member
    SET status = p_status
    WHERE member_id = p_member_id;
    
    SELECT ROW_COUNT() AS affected_rows;
END//
DELIMITER ;

-- Check if email exists
DELIMITER //
CREATE PROCEDURE sp_check_email_exists(
    IN p_email VARCHAR(100)
)
BEGIN
    SELECT 
        CASE WHEN COUNT(*) > 0 THEN 1 ELSE 0 END AS email_exists
    FROM user
    WHERE email = p_email;
END//
DELIMITER ;

-- ============================================
-- TRAINER PROCEDURES
-- ============================================

-- Get trainer by ID
DELIMITER //
CREATE PROCEDURE sp_get_trainer_by_id(
    IN p_trainer_id INT
)
BEGIN
    SELECT * FROM v_trainer_details
    WHERE trainer_id = p_trainer_id;
END//
DELIMITER ;

-- Get all trainers
DELIMITER //
CREATE PROCEDURE sp_get_all_trainers(
    IN p_status VARCHAR(20)
)
BEGIN
    IF p_status IS NULL OR p_status = '' THEN
        SELECT * FROM v_trainer_details
        ORDER BY trainer_id DESC;
    ELSE
        SELECT * FROM v_trainer_details
        WHERE status = p_status
        ORDER BY trainer_id DESC;
    END IF;
END//
DELIMITER ;

-- Drop and recreate the procedure
DROP PROCEDURE IF EXISTS sp_get_trainer_clients;

DELIMITER //

CREATE PROCEDURE sp_get_trainer_clients(
    IN p_trainer_id INT
)
BEGIN
    -- Get all members who have bookings with this trainer
    SELECT DISTINCT
        m.member_id,
        CONCAT(m.first_name, ' ', m.last_name) AS member_name,
        m.phone,
        m.membership_type,
        m.join_date,
        u.email,
        mp.total_workouts,
        mp.performance_score,
        mp.current_streak_days,
        COUNT(b.booking_id) AS total_sessions,
        SUM(CASE WHEN b.status = 'completed' THEN 1 ELSE 0 END) AS completed_sessions
    FROM member m
    JOIN user u ON m.user_id = u.user_id
    LEFT JOIN member_progress mp ON m.member_id = mp.member_id
    LEFT JOIN booking b ON m.member_id = b.member_id
    LEFT JOIN session s ON b.session_id = s.session_id
    WHERE s.trainer_id = p_trainer_id
        AND m.status = 'active'
    GROUP BY m.member_id, m.first_name, m.last_name, m.phone, m.membership_type, 
             m.join_date, u.email, mp.total_workouts, mp.performance_score, mp.current_streak_days
    ORDER BY m.join_date DESC;
END //

DELIMITER ;

-- Get trainer statistics
DELIMITER //
CREATE PROCEDURE sp_get_trainer_stats(
    IN p_trainer_id INT
)
BEGIN
    SELECT 
        COUNT(DISTINCT s.session_id) AS total_sessions,
        COUNT(DISTINCT CASE WHEN s.status = 'completed' THEN s.session_id END) AS completed_sessions,
        COUNT(DISTINCT b.member_id) AS total_clients,
        COUNT(DISTINCT wp.plan_id) AS total_plans,
        COALESCE(AVG(CASE WHEN b.attended THEN 100 ELSE 0 END), 0) AS attendance_rate
    FROM trainer t
    LEFT JOIN session s ON t.trainer_id = s.trainer_id
    LEFT JOIN booking b ON s.session_id = b.session_id
    LEFT JOIN workout_plan wp ON t.trainer_id = wp.created_by_trainer_id
    WHERE t.trainer_id = p_trainer_id
    GROUP BY t.trainer_id;
END//
DELIMITER ;

-- ============================================
-- WORKOUT LOG PROCEDURES
-- ============================================

-- Log workout
DELIMITER //
CREATE PROCEDURE sp_log_workout(
    IN p_member_id INT,
    IN p_exercise_id INT,
    IN p_workout_date DATE,
    IN p_sets INT,
    IN p_reps INT,
    IN p_weight DECIMAL(6,2),
    IN p_duration INT,
    IN p_calories DECIMAL(7,2),
    IN p_notes TEXT
)
BEGIN
    INSERT INTO workout_log (
        member_id,
        exercise_id,
        workout_date,
        sets_completed,
        reps_completed,
        weight_used,
        duration_minutes,
        calories_burned,
        notes
    ) VALUES (
        p_member_id,
        p_exercise_id,
        COALESCE(p_workout_date, CURDATE()),
        p_sets,
        p_reps,
        p_weight,
        p_duration,
        p_calories,
        p_notes
    );
    
    SELECT LAST_INSERT_ID() AS log_id;
END//
DELIMITER ;

-- Get workout history
DELIMITER //
CREATE PROCEDURE sp_get_workout_history(
    IN p_member_id INT,
    IN p_days_back INT
)
BEGIN
    IF p_days_back IS NULL OR p_days_back = 0 THEN
        SET p_days_back = 30;
    END IF;
    
    SELECT 
        wl.log_id,
        wl.exercise_id,
        e.name AS exercise_name,
        e.category,
        wl.workout_date,
        wl.sets_completed,
        wl.reps_completed,
        wl.weight_used,
        wl.duration_minutes,
        wl.calories_burned,
        wl.notes
    FROM workout_log wl
    JOIN exercise e ON wl.exercise_id = e.exercise_id
    WHERE wl.member_id = p_member_id
        AND wl.workout_date >= DATE_SUB(CURDATE(), INTERVAL p_days_back DAY)
    ORDER BY wl.workout_date DESC, wl.created_at DESC;
END//
DELIMITER ;

-- Get today's workouts
DELIMITER //
CREATE PROCEDURE sp_get_todays_workouts(
    IN p_member_id INT
)
BEGIN
    SELECT 
        wl.log_id,
        e.name AS exercise_name,
        e.category,
        wl.sets_completed,
        wl.reps_completed,
        wl.weight_used,
        wl.duration_minutes,
        wl.calories_burned
    FROM workout_log wl
    JOIN exercise e ON wl.exercise_id = e.exercise_id
    WHERE wl.member_id = p_member_id
        AND wl.workout_date = CURDATE()
    ORDER BY wl.created_at DESC;
END//
DELIMITER ;

-- Delete workout log
DELIMITER //
CREATE PROCEDURE sp_delete_workout_log(
    IN p_log_id INT,
    IN p_member_id INT
)
BEGIN
    DELETE FROM workout_log
    WHERE log_id = p_log_id
        AND member_id = p_member_id;
    
    SELECT ROW_COUNT() AS affected_rows;
END//
DELIMITER ;

-- ============================================
-- PROGRESS PROCEDURES
-- ============================================

-- Get member progress summary
DELIMITER //
CREATE PROCEDURE sp_get_progress_summary(
    IN p_member_id INT
)
BEGIN
    SELECT 
        p.member_id,
        p.total_workouts,
        p.total_calories_burned,
        p.current_streak_days,
        p.longest_streak_days,
        p.last_workout_date,
        p.performance_score,
        CASE 
            WHEN p.performance_score >= 80 THEN 'Excellent'
            WHEN p.performance_score >= 60 THEN 'Good'
            WHEN p.performance_score >= 40 THEN 'Average'
            WHEN p.performance_score >= 20 THEN 'Below Average'
            ELSE 'Poor'
        END AS performance_category
    FROM member_progress p
    WHERE p.member_id = p_member_id;
END//
DELIMITER ;

-- Get progress over time
DELIMITER //
CREATE PROCEDURE sp_get_progress_over_time(
    IN p_member_id INT,
    IN p_days INT
)
BEGIN
    IF p_days IS NULL OR p_days = 0 THEN
        SET p_days = 30;
    END IF;
    
    SELECT 
        workout_date,
        COUNT(*) AS workouts,
        SUM(calories_burned) AS calories,
        SUM(duration_minutes) AS total_minutes
    FROM workout_log
    WHERE member_id = p_member_id
        AND workout_date >= DATE_SUB(CURDATE(), INTERVAL p_days DAY)
    GROUP BY workout_date
    ORDER BY workout_date;
END//
DELIMITER ;

-- Get personal bests
DELIMITER //
CREATE PROCEDURE sp_get_personal_bests(
    IN p_member_id INT
)
BEGIN
    SELECT 
        e.name AS exercise_name,
        e.category,
        pb.best_weight,
        pb.best_reps,
        pb.best_duration_minutes,
        pb.achieved_date
    FROM exercise_personal_best pb
    JOIN exercise e ON pb.exercise_id = e.exercise_id
    WHERE pb.member_id = p_member_id
    ORDER BY pb.achieved_date DESC;
END//
DELIMITER ;

-- ============================================
-- EXERCISE PROCEDURES
-- ============================================

-- Get all exercises
DELIMITER //
CREATE PROCEDURE sp_get_all_exercises()
BEGIN
    SELECT 
        exercise_id,
        name,
        description,
        category,
        muscle_group,
        difficulty_level,
        calories_per_minute
    FROM exercise
    ORDER BY category, name;
END//
DELIMITER ;

-- Get exercises by category
DELIMITER //
CREATE PROCEDURE sp_get_exercises_by_category(
    IN p_category VARCHAR(50)
)
BEGIN
    SELECT 
        exercise_id,
        name,
        description,
        category,
        muscle_group,
        difficulty_level,
        calories_per_minute
    FROM exercise
    WHERE category = p_category
    ORDER BY name;
END//
DELIMITER ;

-- Get exercise by ID
DELIMITER //
CREATE PROCEDURE sp_get_exercise_by_id(
    IN p_exercise_id INT
)
BEGIN
    SELECT 
        exercise_id,
        name,
        description,
        category,
        muscle_group,
        difficulty_level,
        calories_per_minute
    FROM exercise
    WHERE exercise_id = p_exercise_id;
END//
DELIMITER ;

-- ============================================
-- SESSION PROCEDURES
-- ============================================

-- Create session
DELIMITER //
CREATE PROCEDURE sp_create_session(
    IN p_trainer_id INT,
    IN p_session_type VARCHAR(50),
    IN p_session_date DATE,
    IN p_start_time TIME,
    IN p_end_time TIME,
    IN p_location VARCHAR(100),
    IN p_max_capacity INT
)
BEGIN
    INSERT INTO session (
        trainer_id,
        session_type,
        session_date,
        start_time,
        end_time,
        location,
        max_capacity,
        status
    ) VALUES (
        p_trainer_id,
        p_session_type,
        p_session_date,
        p_start_time,
        p_end_time,
        p_location,
        p_max_capacity,
        'scheduled'
    );
    
    SELECT LAST_INSERT_ID() AS session_id;
END//
DELIMITER ;

-- Get available sessions
DELIMITER //
CREATE PROCEDURE sp_get_available_sessions(
    IN p_days_ahead INT
)
BEGIN
    IF p_days_ahead IS NULL OR p_days_ahead = 0 THEN
        SET p_days_ahead = 14;
    END IF;
    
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
    WHERE s.session_date BETWEEN CURDATE() AND DATE_ADD(CURDATE(), INTERVAL p_days_ahead DAY)
        AND s.status = 'scheduled'
        AND s.current_bookings < s.max_capacity
    ORDER BY s.session_date, s.start_time;
END//
DELIMITER ;

-- Get trainer sessions
DELIMITER //
CREATE PROCEDURE sp_get_trainer_sessions(
    IN p_trainer_id INT,
    IN p_days_ahead INT
)
BEGIN
    IF p_days_ahead IS NULL OR p_days_ahead = 0 THEN
        SET p_days_ahead = 30;
    END IF;
    
    SELECT 
        s.session_id,
        s.session_type,
        s.session_date,
        s.start_time,
        s.end_time,
        s.location,
        s.max_capacity,
        s.current_bookings,
        s.status
    FROM session s
    WHERE s.trainer_id = p_trainer_id
        AND s.session_date BETWEEN CURDATE() AND DATE_ADD(CURDATE(), INTERVAL p_days_ahead DAY)
    ORDER BY s.session_date, s.start_time;
END//
DELIMITER ;

-- Cancel session
DELIMITER //
CREATE PROCEDURE sp_cancel_session(
    IN p_session_id INT
)
BEGIN
    UPDATE session
    SET status = 'cancelled'
    WHERE session_id = p_session_id;
    
    -- Cancel all bookings for this session
    UPDATE booking
    SET status = 'cancelled'
    WHERE session_id = p_session_id
        AND status = 'confirmed';
    
    SELECT ROW_COUNT() AS affected_bookings;
END//
DELIMITER ;

-- ============================================
-- BOOKING PROCEDURES
-- ============================================

-- Create booking
DELIMITER //
CREATE PROCEDURE sp_create_booking(
    IN p_session_id INT,
    IN p_member_id INT,
    IN p_notes TEXT
)
BEGIN
    DECLARE v_current_bookings INT;
    DECLARE v_max_capacity INT;
    
    -- Check capacity
    SELECT current_bookings, max_capacity
    INTO v_current_bookings, v_max_capacity
    FROM session
    WHERE session_id = p_session_id;
    
    IF v_current_bookings >= v_max_capacity THEN
        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = 'Session is at maximum capacity';
    END IF;
    
    -- Create booking
    INSERT INTO booking (
        session_id,
        member_id,
        status,
        payment_status,
        notes
    ) VALUES (
        p_session_id,
        p_member_id,
        'confirmed',
        'pending',
        p_notes
    );
    
    SELECT LAST_INSERT_ID() AS booking_id;
END//
DELIMITER ;

-- Get member bookings
DELIMITER //
CREATE PROCEDURE sp_get_member_bookings(
    IN p_member_id INT
)
BEGIN
    SELECT 
        b.booking_id,
        b.session_id,
        s.session_type,
        s.session_date,
        s.start_time,
        s.end_time,
        s.location,
        CONCAT(t.first_name, ' ', t.last_name) AS trainer_name,
        b.booking_date,
        b.status,
        b.attended,
        b.payment_status
    FROM booking b
    JOIN session s ON b.session_id = s.session_id
    JOIN trainer t ON s.trainer_id = t.trainer_id
    WHERE b.member_id = p_member_id
    ORDER BY s.session_date DESC, s.start_time DESC;
END//
DELIMITER ;

-- Get upcoming bookings
DELIMITER //
CREATE PROCEDURE sp_get_upcoming_bookings(
    IN p_member_id INT
)
BEGIN
    SELECT 
        b.booking_id,
        b.session_id,
        s.session_type,
        s.session_date,
        s.start_time,
        s.end_time,
        s.location,
        CONCAT(t.first_name, ' ', t.last_name) AS trainer_name,
        b.status,
        b.payment_status
    FROM booking b
    JOIN session s ON b.session_id = s.session_id
    JOIN trainer t ON s.trainer_id = t.trainer_id
    WHERE b.member_id = p_member_id
        AND s.session_date >= CURDATE()
        AND b.status = 'confirmed'
    ORDER BY s.session_date, s.start_time;
END//
DELIMITER ;

-- Cancel booking
DELIMITER //
CREATE PROCEDURE sp_cancel_booking(
    IN p_booking_id INT,
    IN p_member_id INT
)
BEGIN
    UPDATE booking
    SET status = 'cancelled'
    WHERE booking_id = p_booking_id
        AND member_id = p_member_id
        AND status = 'confirmed';
    
    SELECT ROW_COUNT() AS affected_rows;
END//
DELIMITER ;

-- ============================================
-- WORKOUT PLAN PROCEDURES
-- ============================================

-- Get all workout plans
DELIMITER //
CREATE PROCEDURE sp_get_all_workout_plans()
BEGIN
    SELECT * FROM v_workout_plan_details
    WHERE is_active = TRUE
    ORDER BY plan_id DESC;
END//
DELIMITER ;

-- Get member workout plans
DELIMITER //
CREATE PROCEDURE sp_get_member_workout_plans(
    IN p_member_id INT
)
BEGIN
    SELECT 
        mwp.assignment_id,
        wp.plan_id,
        wp.name AS plan_name,
        wp.description,
        wp.difficulty,
        wp.duration_weeks,
        CONCAT(t.first_name, ' ', t.last_name) AS trainer_name,
        mwp.assigned_date,
        mwp.start_date,
        mwp.end_date,
        mwp.status
    FROM member_workout_plan mwp
    JOIN workout_plan wp ON mwp.plan_id = wp.plan_id
    JOIN trainer t ON wp.created_by_trainer_id = t.trainer_id
    WHERE mwp.member_id = p_member_id
    ORDER BY mwp.assigned_date DESC;
END//
DELIMITER ;

-- Get workout plan exercises
DELIMITER //
CREATE PROCEDURE sp_get_workout_plan_exercises(
    IN p_plan_id INT
)
BEGIN
    SELECT 
        wpe.plan_exercise_id,
        e.exercise_id,
        e.name AS exercise_name,
        e.category,
        e.muscle_group,
        wpe.sets,
        wpe.reps,
        wpe.rest_seconds,
        wpe.notes
    FROM workout_plan_exercise wpe
    JOIN exercise e ON wpe.exercise_id = e.exercise_id
    WHERE wpe.plan_id = p_plan_id
    ORDER BY wpe.plan_exercise_id;
END//
DELIMITER ;

-- Fix: Add goal field to trainer workout plans query
DROP PROCEDURE IF EXISTS sp_get_trainer_workout_plans;

DELIMITER //

CREATE PROCEDURE sp_get_trainer_workout_plans(
    IN p_trainer_id INT
)
BEGIN
    SELECT 
        wp.plan_id,
        wp.name,
        wp.description,
        wp.difficulty,
        wp.duration_weeks,
        wp.goal,
        wp.is_active,
        wp.created_date,
        COUNT(DISTINCT wpe.exercise_id) AS total_exercises,
        COUNT(DISTINCT mwp.member_id) AS members_assigned
    FROM workout_plan wp
    LEFT JOIN workout_plan_exercise wpe ON wp.plan_id = wpe.plan_id
    LEFT JOIN member_workout_plan mwp ON wp.plan_id = mwp.plan_id AND mwp.is_active = TRUE
    WHERE wp.trainer_id = p_trainer_id
    GROUP BY wp.plan_id, wp.name, wp.description, wp.difficulty, wp.duration_weeks, wp.goal, wp.is_active, wp.created_date
    ORDER BY wp.created_date DESC;
END //

DELIMITER ;

-- ============================================
-- PAYMENT PROCEDURES
-- ============================================

-- Record payment
DELIMITER //
CREATE PROCEDURE sp_record_payment(
    IN p_member_id INT,
    IN p_amount DECIMAL(10,2),
    IN p_payment_method VARCHAR(20),
    IN p_payment_type VARCHAR(20),
    IN p_description TEXT,
    IN p_transaction_ref VARCHAR(100)
)
BEGIN
    INSERT INTO payment (
        member_id,
        amount,
        payment_method,
        payment_type,
        status,
        transaction_reference,
        description
    ) VALUES (
        p_member_id,
        p_amount,
        p_payment_method,
        COALESCE(p_payment_type, 'membership'),
        'completed',
        p_transaction_ref,
        p_description
    );
    
    SELECT LAST_INSERT_ID() AS payment_id;
END//
DELIMITER ;

-- Get payment history
DELIMITER //
CREATE PROCEDURE sp_get_payment_history(
    IN p_member_id INT
)
BEGIN
    SELECT 
        payment_id,
        amount,
        payment_date,
        payment_method,
        payment_type,
        status,
        transaction_reference,
        description
    FROM payment
    WHERE member_id = p_member_id
    ORDER BY payment_date DESC;
END//
DELIMITER ;

-- Get payment summary
DELIMITER //
CREATE PROCEDURE sp_get_payment_summary(
    IN p_member_id INT
)
BEGIN
    SELECT 
        COUNT(*) AS total_transactions,
        SUM(CASE WHEN status = 'completed' THEN amount ELSE 0 END) AS total_paid,
        SUM(CASE WHEN status = 'pending' THEN amount ELSE 0 END) AS pending_amount,
        MAX(payment_date) AS last_payment_date
    FROM payment
    WHERE member_id = p_member_id;
END//
DELIMITER ;

-- ============================================
-- CONFLICT PROCEDURES
-- ============================================

-- Get pending conflicts
DELIMITER //
CREATE PROCEDURE sp_get_pending_conflicts()
BEGIN
    SELECT * FROM v_pending_conflicts
    ORDER BY severity DESC, detected_at DESC;
END//
DELIMITER ;

-- Resolve conflict
DELIMITER //
CREATE PROCEDURE sp_resolve_conflict(
    IN p_conflict_id INT,
    IN p_resolution_method VARCHAR(50),
    IN p_notes TEXT
)
BEGIN
    UPDATE session_conflict
    SET 
        status = 'resolved',
        resolved_at = NOW(),
        resolution_notes = CONCAT(p_resolution_method, 
            CASE WHEN p_notes IS NOT NULL THEN CONCAT(': ', p_notes) ELSE '' END)
    WHERE conflict_id = p_conflict_id;
    
    SELECT ROW_COUNT() AS affected_rows;
END//
DELIMITER ;

-- ============================================
-- NOTIFICATION PROCEDURES
-- ============================================

-- Get user notifications
DELIMITER //
CREATE PROCEDURE sp_get_user_notifications(
    IN p_user_id INT,
    IN p_unread_only BOOLEAN
)
BEGIN
    IF p_unread_only THEN
        SELECT 
            notification_id,
            title,
            message,
            notification_type,
            is_read,
            created_at
        FROM notification
        WHERE user_id = p_user_id
            AND is_read = FALSE
        ORDER BY created_at DESC;
    ELSE
        SELECT 
            notification_id,
            title,
            message,
            notification_type,
            is_read,
            created_at
        FROM notification
        WHERE user_id = p_user_id
        ORDER BY created_at DESC
        LIMIT 50;
    END IF;
END//
DELIMITER ;

-- Mark notification as read
DELIMITER //
CREATE PROCEDURE sp_mark_notification_read(
    IN p_notification_id INT
)
BEGIN
    UPDATE notification
    SET is_read = TRUE
    WHERE notification_id = p_notification_id;
    
    SELECT ROW_COUNT() AS affected_rows;
END//
DELIMITER ;

-- Get unread count
DELIMITER //
CREATE PROCEDURE sp_get_unread_notification_count(
    IN p_user_id INT
)
BEGIN
    SELECT COUNT(*) AS unread_count
    FROM notification
    WHERE user_id = p_user_id
        AND is_read = FALSE;
END//
DELIMITER ;

-- ============================================
-- REPORT PROCEDURES
-- ============================================

-- Dashboard summary
DELIMITER //
CREATE PROCEDURE sp_get_dashboard_summary()
BEGIN
    SELECT * FROM v_admin_dashboard_summary;
END//
DELIMITER ;

-- Member activity report
DELIMITER //
CREATE PROCEDURE sp_get_member_activity_report()
BEGIN
    SELECT 
        COUNT(*) AS total_active_members,
        SUM(CASE WHEN DATE(m.created_at) >= DATE_SUB(CURDATE(), INTERVAL 30 DAY) THEN 1 ELSE 0 END) AS new_members_this_month,
        COUNT(CASE WHEN p.last_workout_date >= DATE_SUB(CURDATE(), INTERVAL 7 DAY) THEN 1 END) AS active_this_week,
        COUNT(CASE WHEN p.last_workout_date < DATE_SUB(CURDATE(), INTERVAL 30 DAY) OR p.last_workout_date IS NULL THEN 1 END) AS inactive_30_days
    FROM member m
    LEFT JOIN member_progress p ON m.member_id = p.member_id
    WHERE m.status = 'active';
    
    -- Top performers
    SELECT 
        m.member_id,
        CONCAT(m.first_name, ' ', m.last_name) AS member_name,
        m.membership_type,
        p.performance_score,
        p.total_workouts,
        p.current_streak_days
    FROM member m
    JOIN member_progress p ON m.member_id = p.member_id
    WHERE m.status = 'active'
    ORDER BY p.performance_score DESC
    LIMIT 10;
END//
DELIMITER ;

-- Revenue report
DELIMITER //
CREATE PROCEDURE sp_get_revenue_report()
BEGIN
    -- Total revenue
    SELECT 
        COUNT(*) AS total_transactions,
        SUM(amount) AS total_revenue,
        AVG(amount) AS average_transaction,
        SUM(CASE WHEN payment_type = 'membership' THEN amount ELSE 0 END) AS membership_revenue,
        SUM(CASE WHEN payment_type = 'session' THEN amount ELSE 0 END) AS session_revenue
    FROM payment
    WHERE status = 'completed';
    
    -- Revenue by membership type
    SELECT * FROM v_revenue_by_membership;
    
    -- Monthly revenue trend (last 6 months)
    SELECT 
        DATE_FORMAT(payment_date, '%Y-%m') AS month,
        COUNT(*) AS transactions,
        SUM(amount) AS revenue
    FROM payment
    WHERE status = 'completed'
        AND payment_date >= DATE_SUB(CURDATE(), INTERVAL 6 MONTH)
    GROUP BY DATE_FORMAT(payment_date, '%Y-%m')
    ORDER BY month DESC;
END//
DELIMITER ;

-- Trainer performance report
DELIMITER //
CREATE PROCEDURE sp_get_trainer_performance_report()
BEGIN
    SELECT * FROM v_trainer_performance
    ORDER BY attendance_rate DESC;
END//
DELIMITER ;

-- Session utilization report
DELIMITER //
CREATE PROCEDURE sp_get_session_utilization_report()
BEGIN
    -- Overall utilization
    SELECT 
        COUNT(*) AS total_sessions,
        SUM(max_capacity) AS total_capacity,
        SUM(current_bookings) AS total_bookings,
        ROUND((SUM(current_bookings) / SUM(max_capacity)) * 100, 2) AS overall_utilization
    FROM session
    WHERE session_date >= DATE_SUB(CURDATE(), INTERVAL 30 DAY)
        AND status IN ('scheduled', 'completed');
    
    -- Utilization by session type
    SELECT 
        session_type,
        COUNT(*) AS sessions,
        SUM(max_capacity) AS capacity,
        SUM(current_bookings) AS bookings,
        ROUND((SUM(current_bookings) / SUM(max_capacity)) * 100, 2) AS utilization_rate
    FROM session
    WHERE session_date >= DATE_SUB(CURDATE(), INTERVAL 30 DAY)
        AND status IN ('scheduled', 'completed')
    GROUP BY session_type;
END//
DELIMITER ;

-- Member progress report
DELIMITER //
CREATE PROCEDURE sp_get_member_progress_report()
BEGIN
    SELECT 
        COUNT(*) AS total_members,
        SUM(CASE WHEN performance_score >= 80 THEN 1 ELSE 0 END) AS excellent_performers,
        SUM(CASE WHEN performance_score >= 60 AND performance_score < 80 THEN 1 ELSE 0 END) AS good_performers,
        SUM(CASE WHEN performance_score >= 40 AND performance_score < 60 THEN 1 ELSE 0 END) AS average_performers,
        SUM(CASE WHEN performance_score < 40 THEN 1 ELSE 0 END) AS below_average,
        AVG(total_workouts) AS avg_workouts,
        AVG(performance_score) AS avg_score
    FROM member_progress;
    
    -- Progress distribution
    SELECT 
        CASE 
            WHEN performance_score >= 80 THEN 'Excellent'
            WHEN performance_score >= 60 THEN 'Good'
            WHEN performance_score >= 40 THEN 'Average'
            ELSE 'Below Average'
        END AS category,
        COUNT(*) AS member_count
    FROM member_progress
    GROUP BY category
    ORDER BY member_count DESC;
END//
DELIMITER ;

-- ============================================
-- SESSION MANAGEMENT PROCEDURES
-- ============================================

-- Update session
DROP PROCEDURE IF EXISTS sp_update_session;

DELIMITER //

CREATE PROCEDURE sp_update_session(
    IN p_session_id INT,
    IN p_session_date DATE,
    IN p_start_time TIME,
    IN p_end_time TIME,
    IN p_location VARCHAR(100),
    IN p_max_capacity INT
)
BEGIN
    UPDATE session
    SET session_date = p_session_date,
        start_time = p_start_time,
        end_time = p_end_time,
        location = p_location,
        max_capacity = p_max_capacity
    WHERE session_id = p_session_id;
    
    SELECT ROW_COUNT() AS affected_rows;
END //

DELIMITER ;


-- Get members booked for a session
DROP PROCEDURE IF EXISTS sp_get_session_members;

DELIMITER //

CREATE PROCEDURE sp_get_session_members(
    IN p_session_id INT
)
BEGIN
    SELECT 
        m.member_id,
        m.user_id,
        CONCAT(m.first_name, ' ', m.last_name) AS member_name,
        u.email,
        b.booking_id
    FROM booking b
    JOIN member m ON b.member_id = m.member_id
    JOIN user u ON m.user_id = u.user_id
    WHERE b.session_id = p_session_id
        AND b.status = 'confirmed';
END //

DELIMITER ;


-- ============================================
-- WORKOUT PLAN MANAGEMENT PROCEDURES
-- ============================================

-- Create workout plan
DROP PROCEDURE IF EXISTS sp_create_workout_plan;

DELIMITER //

CREATE PROCEDURE sp_create_workout_plan(
    IN p_name VARCHAR(100),
    IN p_description TEXT,
    IN p_trainer_id INT,
    IN p_difficulty ENUM('beginner', 'intermediate', 'advanced'),
    IN p_duration_weeks INT,
    IN p_goal VARCHAR(100)
)
BEGIN
    INSERT INTO workout_plan (name, description, trainer_id, difficulty, duration_weeks, goal, is_active)
    VALUES (p_name, p_description, p_trainer_id, p_difficulty, p_duration_weeks, p_goal, TRUE);
    
    SELECT LAST_INSERT_ID() AS plan_id;
END //

DELIMITER ;


-- Update workout plan
DROP PROCEDURE IF EXISTS sp_update_workout_plan;

DELIMITER //

CREATE PROCEDURE sp_update_workout_plan(
    IN p_plan_id INT,
    IN p_name VARCHAR(100),
    IN p_description TEXT,
    IN p_difficulty ENUM('beginner', 'intermediate', 'advanced'),
    IN p_duration_weeks INT,
    IN p_goal VARCHAR(100)
)
BEGIN
    UPDATE workout_plan
    SET name = p_name,
        description = p_description,
        difficulty = p_difficulty,
        duration_weeks = p_duration_weeks,
        goal = p_goal
    WHERE plan_id = p_plan_id;
    
    SELECT ROW_COUNT() AS affected_rows;
END //

DELIMITER ;


-- Delete workout plan
DROP PROCEDURE IF EXISTS sp_delete_workout_plan;

DELIMITER //

CREATE PROCEDURE sp_delete_workout_plan(
    IN p_plan_id INT
)
BEGIN
    -- Set is_active to false instead of deleting
    UPDATE workout_plan
    SET is_active = FALSE
    WHERE plan_id = p_plan_id;
    
    SELECT ROW_COUNT() AS affected_rows;
END //

DELIMITER ;


-- Get members assigned to a workout plan
DROP PROCEDURE IF EXISTS sp_get_plan_members;

DELIMITER //

CREATE PROCEDURE sp_get_plan_members(
    IN p_plan_id INT
)
BEGIN
    SELECT 
        m.member_id,
        m.user_id,
        CONCAT(m.first_name, ' ', m.last_name) AS member_name,
        u.email
    FROM member_workout_plan mwp
    JOIN member m ON mwp.member_id = m.member_id
    JOIN user u ON m.user_id = u.user_id
    WHERE mwp.plan_id = p_plan_id
        AND mwp.is_active = TRUE;
END //

DELIMITER ;


-- Get workout plan by ID
DROP PROCEDURE IF EXISTS sp_get_workout_plan_by_id;

DELIMITER //

CREATE PROCEDURE sp_get_workout_plan_by_id(
    IN p_plan_id INT
)
BEGIN
    SELECT 
        wp.plan_id,
        wp.name,
        wp.description,
        wp.trainer_id,
        wp.difficulty,
        wp.duration_weeks,
        wp.goal,
        wp.is_active,
        wp.created_date,
        CONCAT(t.first_name, ' ', t.last_name) AS trainer_name
    FROM workout_plan wp
    JOIN trainer t ON wp.trainer_id = t.trainer_id
    WHERE wp.plan_id = p_plan_id;
END //

DELIMITER ;


-- ============================================
-- STORED PROCEDURES: PROGRESS TRACKING
-- ============================================

DELIMITER //

DROP PROCEDURE IF EXISTS sp_update_plan_progress //

CREATE PROCEDURE sp_update_plan_progress(
    IN p_member_id INT,
    IN p_plan_id INT
)
BEGIN
    DECLARE total_exercises INT DEFAULT 0;
    DECLARE completed_exercises INT DEFAULT 0;
    DECLARE progress_pct DECIMAL(5,2) DEFAULT 0.00;
    DECLARE current_status VARCHAR(20);
    
    -- Get total exercises in the plan
    SELECT COUNT(DISTINCT exercise_id)
    INTO total_exercises
    FROM workout_plan_exercise
    WHERE plan_id = p_plan_id;
    
    -- Get completed exercises by member
    SELECT COUNT(DISTINCT exercise_id)
    INTO completed_exercises
    FROM exercise_completion
    WHERE member_id = p_member_id AND plan_id = p_plan_id;
    
    -- Calculate progress percentage
    IF total_exercises > 0 THEN
        SET progress_pct = (completed_exercises / total_exercises) * 100;
    END IF;
    
    -- Determine status
    IF progress_pct = 0 THEN
        SET current_status = 'not_started';
    ELSEIF progress_pct >= 100 THEN
        SET current_status = 'completed';
    ELSE
        SET current_status = 'in_progress';
    END IF;
    
    -- Update member_workout_plan
    UPDATE member_workout_plan
    SET 
        progress_percentage = progress_pct,
        completion_status = current_status,
        started_date = CASE 
            WHEN started_date IS NULL AND progress_pct > 0 THEN NOW()
            ELSE started_date
        END,
        completed_date = CASE 
            WHEN progress_pct >= 100 AND completed_date IS NULL THEN NOW()
            WHEN progress_pct < 100 THEN NULL
            ELSE completed_date
        END,
        last_updated = NOW()
    WHERE member_id = p_member_id AND plan_id = p_plan_id;
    
    -- Return updated progress
    SELECT 
        progress_percentage,
        completion_status,
        total_exercises,
        completed_exercises
    FROM member_workout_plan
    WHERE member_id = p_member_id AND plan_id = p_plan_id;
END //

DELIMITER ;

DELIMITER //

DROP PROCEDURE IF EXISTS sp_log_exercise_completion //

CREATE PROCEDURE sp_log_exercise_completion(
    IN p_member_id INT,
    IN p_plan_id INT,
    IN p_exercise_id INT,
    IN p_workout_log_id INT
)
BEGIN
    -- Insert completion record (ignore if already exists)
    INSERT IGNORE INTO exercise_completion (member_id, plan_id, exercise_id, workout_log_id, completed_date)
    VALUES (p_member_id, p_plan_id, p_exercise_id, p_workout_log_id, NOW());
    
    -- Get counts for immediate feedback
    SELECT 
        COUNT(DISTINCT exercise_id) as completed_count
    FROM exercise_completion
    WHERE member_id = p_member_id AND plan_id = p_plan_id;
END //

DELIMITER ;

DELIMITER //

DROP PROCEDURE IF EXISTS sp_get_member_progress //

CREATE PROCEDURE sp_get_member_progress(
    IN p_member_id INT
)
BEGIN
    SELECT 
        wp.plan_id,
        wp.name AS plan_name,
        wp.difficulty,
        wp.duration_weeks,
        COALESCE(mwp.progress_percentage, 0) AS progress_percentage,
        COALESCE(mwp.completion_status, 'not_started') AS completion_status,
        mwp.started_date,
        mwp.completed_date,
        mwp.last_updated,
        COUNT(DISTINCT wpe.exercise_id) AS total_exercises,
        COUNT(DISTINCT ec.exercise_id) AS completed_exercises,
        CONCAT(t.first_name, ' ', t.last_name) AS trainer_name
    FROM member_workout_plan mwp
    JOIN workout_plan wp ON mwp.plan_id = wp.plan_id
    JOIN trainer t ON wp.created_by_trainer_id = t.trainer_id
    LEFT JOIN workout_plan_exercise wpe ON wp.plan_id = wpe.plan_id
    LEFT JOIN exercise_completion ec ON mwp.plan_id = ec.plan_id AND mwp.member_id = ec.member_id
    WHERE mwp.member_id = p_member_id
    GROUP BY wp.plan_id, wp.name, wp.difficulty, wp.duration_weeks, 
             mwp.progress_percentage, mwp.completion_status, mwp.started_date, 
             mwp.completed_date, mwp.last_updated, t.first_name, t.last_name
    ORDER BY mwp.last_updated DESC;
END //

DELIMITER ;

DELIMITER //

DROP PROCEDURE IF EXISTS sp_get_trainer_member_progress //

CREATE PROCEDURE sp_get_trainer_member_progress(
    IN p_trainer_id INT
)
BEGIN
    SELECT 
        m.member_id,
        CONCAT(m.first_name, ' ', m.last_name) AS member_name,
        wp.plan_id,
        wp.name AS plan_name,
        COALESCE(mwp.progress_percentage, 0) AS progress_percentage,
        COALESCE(mwp.completion_status, 'not_started') AS completion_status,
        mwp.started_date,
        mwp.last_updated,
        DATEDIFF(NOW(), mwp.started_date) AS days_active,
        COUNT(DISTINCT ec.exercise_id) AS completed_exercises,
        COUNT(DISTINCT wpe.exercise_id) AS total_exercises,
        CASE 
            WHEN mwp.progress_percentage < 25 AND DATEDIFF(NOW(), mwp.started_date) > 7 THEN 'struggling'
            WHEN mwp.progress_percentage > 75 THEN 'excelling'
            ELSE 'on_track'
        END AS performance_status
    FROM member_workout_plan mwp
    JOIN member m ON mwp.member_id = m.member_id
    JOIN workout_plan wp ON mwp.plan_id = wp.plan_id
    LEFT JOIN workout_plan_exercise wpe ON wp.plan_id = wpe.plan_id
    LEFT JOIN exercise_completion ec ON mwp.plan_id = ec.plan_id AND mwp.member_id = ec.member_id
    WHERE wp.created_by_trainer_id = p_trainer_id
    GROUP BY m.member_id, m.first_name, m.last_name, wp.plan_id, wp.name,
             mwp.progress_percentage, mwp.completion_status, mwp.started_date, mwp.last_updated
    ORDER BY performance_status DESC, mwp.last_updated DESC;
END //

DELIMITER ;

DELIMITER //

DROP PROCEDURE IF EXISTS sp_get_plan_effectiveness //

CREATE PROCEDURE sp_get_plan_effectiveness()
BEGIN
    SELECT 
        wp.plan_id,
        wp.name AS plan_name,
        wp.difficulty,
        CONCAT(t.first_name, ' ', t.last_name) AS trainer_name,
        COUNT(DISTINCT mwp.member_id) AS total_members,
        SUM(CASE WHEN mwp.completion_status = 'completed' THEN 1 ELSE 0 END) AS completed_members,
        SUM(CASE WHEN mwp.completion_status = 'in_progress' THEN 1 ELSE 0 END) AS in_progress_members,
        COALESCE(AVG(mwp.progress_percentage), 0) AS avg_progress,
        AVG(DATEDIFF(mwp.completed_date, mwp.started_date)) AS avg_completion_days,
        CASE 
            WHEN COUNT(DISTINCT mwp.member_id) > 0 THEN
                (SUM(CASE WHEN mwp.completion_status = 'completed' THEN 1 ELSE 0 END) / COUNT(DISTINCT mwp.member_id) * 100)
            ELSE 0
        END AS completion_rate
    FROM workout_plan wp
    JOIN trainer t ON wp.created_by_trainer_id = t.trainer_id
    LEFT JOIN member_workout_plan mwp ON wp.plan_id = mwp.plan_id
    WHERE wp.is_active = TRUE
    GROUP BY wp.plan_id, wp.name, wp.difficulty, t.first_name, t.last_name
    HAVING total_members > 0
    ORDER BY completion_rate DESC, avg_progress DESC;
END //

DELIMITER ;

-- Success message
SELECT 'Progress tracking stored procedures created successfully!' AS status;

-- ============================================
-- STORED PROCEDURES: CONFLICT RESOLUTION
-- ============================================

DELIMITER //

DROP PROCEDURE IF EXISTS sp_detect_conflicts //

CREATE PROCEDURE sp_detect_conflicts(
    IN p_session_id INT
)
BEGIN
    DECLARE v_trainer_id INT;
    DECLARE v_session_date DATE;
    DECLARE v_start_time TIME;
    DECLARE v_end_time TIME;
    
    -- Get session details
    SELECT trainer_id, session_date, start_time, end_time
    INTO v_trainer_id, v_session_date, v_start_time, v_end_time
    FROM session
    WHERE session_id = p_session_id;
    
    -- Check for trainer double-booking
    SELECT 
        s.session_id,
        'double_booking' AS conflict_type,
        s.session_type,
        s.start_time,
        s.end_time,
        s.current_bookings,
        s.max_capacity
    FROM session s
    WHERE s.trainer_id = v_trainer_id
        AND s.session_id != p_session_id
        AND s.session_date = v_session_date
        AND s.status = 'scheduled'
        AND (
            (v_start_time BETWEEN s.start_time AND s.end_time) OR
            (v_end_time BETWEEN s.start_time AND s.end_time) OR
            (s.start_time BETWEEN v_start_time AND v_end_time)
        );
END //

DELIMITER ;

DELIMITER //

DROP PROCEDURE IF EXISTS sp_find_alternative_trainers //

CREATE PROCEDURE sp_find_alternative_trainers(
    IN p_original_trainer_id INT,
    IN p_session_date DATE,
    IN p_start_time TIME,
    IN p_end_time TIME
)
BEGIN
    DECLARE v_specialization VARCHAR(100);
    DECLARE v_day_of_week VARCHAR(20);
    
    -- Get original trainer's specialization
    SELECT specialization INTO v_specialization
    FROM trainer
    WHERE trainer_id = p_original_trainer_id;
    
    -- Get day of week
    SET v_day_of_week = LOWER(DAYNAME(p_session_date));
    
    -- Find available trainers with similar specialization
    SELECT 
        t.trainer_id,
        CONCAT(t.first_name, ' ', t.last_name) AS trainer_name,
        t.specialization,
        ta.start_time AS available_start,
        ta.end_time AS available_end,
        CASE 
            WHEN t.specialization = v_specialization THEN 100
            ELSE 70
        END AS match_score
    FROM trainer t
    JOIN trainer_availability ta ON t.trainer_id = ta.trainer_id
    WHERE t.trainer_id != p_original_trainer_id
        AND t.status = 'active'
        AND ta.day_of_week = v_day_of_week
        AND ta.is_available = TRUE
        AND p_start_time >= ta.start_time
        AND p_end_time <= ta.end_time
        AND NOT EXISTS (
            SELECT 1 FROM session s
            WHERE s.trainer_id = t.trainer_id
                AND s.session_date = p_session_date
                AND s.status = 'scheduled'
                AND (
                    (p_start_time BETWEEN s.start_time AND s.end_time) OR
                    (p_end_time BETWEEN s.start_time AND s.end_time)
                )
        )
    ORDER BY match_score DESC, t.trainer_id
    LIMIT 5;
END //

DELIMITER ;

DELIMITER //

DROP PROCEDURE IF EXISTS sp_calculate_member_priority //

CREATE PROCEDURE sp_calculate_member_priority(
    IN p_member_id INT
)
BEGIN
    DECLARE v_membership_score INT DEFAULT 0;
    DECLARE v_loyalty_score INT DEFAULT 0;
    DECLARE v_booking_count INT DEFAULT 0;
    DECLARE v_days_member INT DEFAULT 0;
    DECLARE v_total_score INT DEFAULT 0;
    
    -- Get membership type score
    SELECT 
        CASE 
            WHEN membership_type = 'vip' THEN 100
            WHEN membership_type = 'premium' THEN 75
            WHEN membership_type = 'basic' THEN 50
            ELSE 50
        END,
        DATEDIFF(NOW(), join_date)
    INTO v_membership_score, v_days_member
    FROM member
    WHERE member_id = p_member_id;
    
    -- Get booking history count
    SELECT COUNT(*)
    INTO v_booking_count
    FROM booking
    WHERE member_id = p_member_id AND status = 'completed';
    
    -- Calculate loyalty score
    SET v_loyalty_score = LEAST(v_booking_count DIV 10, 25);
    SET v_loyalty_score = v_loyalty_score + LEAST(v_days_member DIV 30, 25);
    
    -- Total score
    SET v_total_score = v_membership_score + v_loyalty_score;
    
    -- Update member record
    UPDATE member
    SET priority_score = v_total_score,
        loyalty_points = v_booking_count
    WHERE member_id = p_member_id;
    
    -- Return scores
    SELECT 
        v_total_score AS total_priority_score,
        v_membership_score AS membership_score,
        v_loyalty_score AS loyalty_score,
        v_booking_count AS total_bookings,
        v_days_member AS days_as_member;
END //

DELIMITER ;

DELIMITER //

DROP PROCEDURE IF EXISTS sp_log_conflict //

CREATE PROCEDURE sp_log_conflict(
    IN p_conflict_type VARCHAR(50),
    IN p_session_id INT,
    IN p_trainer_id INT,
    IN p_member_id INT,
    IN p_resolution_details TEXT
)
BEGIN
    INSERT INTO conflict_log (
        conflict_type,
        session_id,
        trainer_id,
        member_id,
        conflict_date,
        resolution_status,
        resolution_details
    ) VALUES (
        p_conflict_type,
        p_session_id,
        p_trainer_id,
        p_member_id,
        NOW(),
        'pending',
        p_resolution_details
    );
    
    SELECT LAST_INSERT_ID() AS conflict_id;
END //

DELIMITER ;

DELIMITER //

DROP PROCEDURE IF EXISTS sp_get_demand_forecast //

CREATE PROCEDURE sp_get_demand_forecast()
BEGIN
    SELECT 
        session_type,
        DAYNAME(session_date) AS day_of_week,
        HOUR(start_time) AS hour_of_day,
        COUNT(*) AS session_count,
        AVG(current_bookings) AS avg_bookings,
        AVG(max_capacity) AS avg_capacity,
        AVG((current_bookings / max_capacity) * 100) AS avg_utilization_rate
    FROM session
    WHERE session_date >= DATE_SUB(NOW(), INTERVAL 30 DAY)
        AND status IN ('scheduled', 'completed')
    GROUP BY session_type, DAYNAME(session_date), HOUR(start_time)
    HAVING session_count > 0
    ORDER BY avg_utilization_rate DESC, session_type, day_of_week;
END //

DELIMITER ;

DELIMITER //

DROP PROCEDURE IF EXISTS sp_check_session_capacity //

CREATE PROCEDURE sp_check_session_capacity(
    IN p_session_id INT
)
BEGIN
    DECLARE v_current INT;
    DECLARE v_max INT;
    DECLARE v_status VARCHAR(20);
    
    SELECT current_bookings, max_capacity, status
    INTO v_current, v_max, v_status
    FROM session
    WHERE session_id = p_session_id;
    
    -- Return capacity status
    SELECT 
        p_session_id AS session_id,
        v_current AS current_bookings,
        v_max AS max_capacity,
        (v_max - v_current) AS available_spots,
        CASE 
            WHEN v_current >= v_max THEN 'full'
            WHEN v_current >= (v_max * 0.9) THEN 'almost_full'
            WHEN v_current >= (v_max * 0.7) THEN 'filling_up'
            ELSE 'available'
        END AS capacity_status,
        ((v_current / v_max) * 100) AS utilization_percentage;
END //

DELIMITER ;

-- Success message
SELECT 'Conflict resolution stored procedures created successfully!' AS status;


