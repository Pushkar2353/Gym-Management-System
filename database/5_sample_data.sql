-- ============================================
-- GYM MANAGEMENT SYSTEM - SAMPLE DATA
-- Demo Data for Testing
-- ============================================

USE gym_management;

-- ============================================
-- SAMPLE USERS (Passwords are hashed)
-- All passwords: Admin123!, Trainer123!, Member123!
-- ============================================

-- Admin user
INSERT INTO user (email, password_hash, role_id, is_active) VALUES
('admin@gym.com', SHA2('Admin123!', 256), 3, TRUE);

-- Trainer users
INSERT INTO user (email, password_hash, role_id, is_active) VALUES
('trainer1@gym.com', SHA2('Trainer123!', 256), 2, TRUE),
('trainer2@gym.com', SHA2('Trainer123!', 256), 2, TRUE),
('trainer3@gym.com', SHA2('Trainer123!', 256), 2, TRUE);

-- Member users
INSERT INTO user (email, password_hash, role_id, is_active) VALUES
('member1@email.com', SHA2('Member123!', 256), 1, TRUE),
('member2@email.com', SHA2('Member123!', 256), 1, TRUE),
('member3@email.com', SHA2('Member123!', 256), 1, TRUE),
('member4@email.com', SHA2('Member123!', 256), 1, TRUE),
('member5@email.com', SHA2('Member123!', 256), 1, TRUE);

-- ============================================
-- SAMPLE TRAINERS
-- ============================================

INSERT INTO trainer (user_id, first_name, last_name, phone, qualification, specialization, hire_date, salary, status) VALUES
(2, 'John', 'Smith', '5551234567', 'ACE Certified Personal Trainer, NASM CPT, BS Exercise Science', 'Strength Training', '2023-01-15', 55000.00, 'active'),
(3, 'Sarah', 'Johnson', '5552345678', 'Certified Yoga Instructor (RYT-500), Pilates Certified', 'Yoga', '2023-03-20', 50000.00, 'active'),
(4, 'Mike', 'Davis', '5553456789', 'CrossFit Level 2 Trainer, CSCS', 'CrossFit', '2023-06-10', 52000.00, 'active');

-- ============================================
-- SAMPLE MEMBERS
-- ============================================

INSERT INTO member (user_id, first_name, last_name, phone, date_of_birth, membership_type, join_date, status, emergency_contact_name, emergency_contact_phone) VALUES
(5, 'John', 'Doe', '5554567890', '1990-05-15', 'premium', '2024-01-10', 'active', 'Jane Doe', '5554567891'),
(6, 'Emily', 'Wilson', '5555678901', '1992-08-22', 'basic', '2024-02-15', 'active', 'Tom Wilson', '5555678902'),
(7, 'David', 'Brown', '5556789012', '1988-03-10', 'vip', '2023-11-05', 'active', 'Lisa Brown', '5556789013'),
(8, 'Jessica', 'Taylor', '5557890123', '1995-12-30', 'premium', '2024-03-01', 'active', 'Mark Taylor', '5557890124'),
(9, 'Michael', 'Anderson', '5558901234', '1991-07-18', 'basic', '2024-04-20', 'active', 'Susan Anderson', '5558901235');

-- ============================================
-- SAMPLE EXERCISES
-- ============================================

INSERT INTO exercise (name, description, category, muscle_group, difficulty_level, calories_per_minute) VALUES
-- Cardio exercises
('Treadmill Running', 'Running on treadmill at moderate pace', 'cardio', 'Full Body', 'beginner', 10.0),
('Cycling', 'Stationary bike cycling', 'cardio', 'Legs', 'beginner', 8.0),
('Rowing Machine', 'Full body rowing exercise', 'cardio', 'Full Body', 'intermediate', 9.0),
('Elliptical', 'Low-impact cardio machine', 'cardio', 'Full Body', 'beginner', 7.0),
('Jump Rope', 'Cardiovascular jump rope exercise', 'cardio', 'Full Body', 'intermediate', 12.0),

-- Strength exercises
('Bench Press', 'Barbell bench press for chest', 'strength', 'Chest', 'intermediate', 5.0),
('Squats', 'Barbell back squat', 'strength', 'Legs', 'intermediate', 6.0),
('Deadlift', 'Conventional barbell deadlift', 'strength', 'Back', 'advanced', 7.0),
('Pull-ups', 'Bodyweight pull-up exercise', 'strength', 'Back', 'intermediate', 5.0),
('Shoulder Press', 'Overhead barbell press', 'strength', 'Shoulders', 'intermediate', 4.5),
('Bicep Curls', 'Dumbbell bicep curls', 'strength', 'Arms', 'beginner', 3.0),
('Tricep Dips', 'Bodyweight tricep dips', 'strength', 'Arms', 'beginner', 4.0),
('Leg Press', 'Machine leg press', 'strength', 'Legs', 'beginner', 5.5),
('Lat Pulldown', 'Cable lat pulldown', 'strength', 'Back', 'beginner', 4.0),

-- Flexibility exercises
('Yoga Flow', 'Vinyasa flow yoga sequence', 'flexibility', 'Full Body', 'beginner', 3.0),
('Pilates', 'Core-focused pilates routine', 'flexibility', 'Core', 'intermediate', 4.0),
('Stretching', 'Full body stretching routine', 'flexibility', 'Full Body', 'beginner', 2.5),

-- Sports exercises
('Basketball Drills', 'Basketball practice and drills', 'sports', 'Full Body', 'intermediate', 8.0),
('Swimming', 'Freestyle swimming', 'sports', 'Full Body', 'intermediate', 9.0),
('Boxing', 'Heavy bag and pad work', 'sports', 'Full Body', 'advanced', 11.0);

-- ============================================
-- SAMPLE WORKOUT PLANS
-- ============================================

INSERT INTO workout_plan (name, description, created_by_trainer_id, difficulty, duration_weeks, is_active) VALUES
('Beginner Strength Builder', 'Perfect for those new to strength training. Focus on compound movements and building foundation.', 1, 'beginner', 8, TRUE),
('Advanced Power Program', 'High-intensity strength program for experienced lifters.', 1, 'advanced', 12, TRUE),
('Yoga Fundamentals', 'Introduction to yoga with focus on flexibility and mindfulness.', 2, 'beginner', 6, TRUE),
('CrossFit Conditioning', 'High-intensity functional fitness program.', 3, 'intermediate', 10, TRUE),
('Weight Loss Cardio Plan', 'Cardio-focused plan for fat loss and endurance.', 1, 'beginner', 8, TRUE);

-- ============================================
-- SAMPLE WORKOUT PLAN EXERCISES
-- ============================================

-- Beginner Strength Builder (Plan 1)
INSERT INTO workout_plan_exercise (plan_id, exercise_id, sets, reps, rest_seconds, notes) VALUES
(1, 6, 3, 10, 90, 'Focus on form, use moderate weight'),
(1, 7, 3, 12, 90, 'Keep back straight, full range of motion'),
(1, 13, 3, 12, 60, 'Controlled movement'),
(1, 11, 3, 12, 60, 'Keep elbows close to body');

-- Advanced Power Program (Plan 2)
INSERT INTO workout_plan_exercise (plan_id, exercise_id, sets, reps, rest_seconds, notes) VALUES
(2, 6, 5, 5, 180, 'Heavy weight, explosive movement'),
(2, 7, 5, 5, 180, 'Maximal load'),
(2, 8, 4, 6, 180, 'Focus on hip drive'),
(2, 9, 4, 8, 120, 'Full range of motion');

-- Yoga Fundamentals (Plan 3)
INSERT INTO workout_plan_exercise (plan_id, exercise_id, sets, reps, rest_seconds, notes) VALUES
(3, 15, 1, 1, 0, '30-minute flow sequence'),
(3, 17, 1, 1, 0, '15-minute stretching routine');

-- CrossFit Conditioning (Plan 4)
INSERT INTO workout_plan_exercise (plan_id, exercise_id, sets, reps, rest_seconds, notes) VALUES
(4, 5, 5, 100, 60, 'For time'),
(4, 7, 5, 20, 60, 'AMRAP style'),
(4, 9, 5, 15, 90, 'Strict form');

-- Weight Loss Cardio (Plan 5)
INSERT INTO workout_plan_exercise (plan_id, exercise_id, sets, reps, rest_seconds, notes) VALUES
(5, 1, 1, 1, 0, '30 minutes moderate pace'),
(5, 2, 1, 1, 0, '20 minutes high resistance'),
(5, 5, 3, 3, 120, '3 minutes work, 2 minutes rest');

-- ============================================
-- ASSIGN WORKOUT PLANS TO MEMBERS
-- ============================================

INSERT INTO member_workout_plan (member_id, plan_id, assigned_date, start_date, end_date, status) VALUES
(1, 1, '2024-01-15', '2024-01-15', '2024-03-15', 'active'),
(2, 5, '2024-02-20', '2024-02-20', '2024-04-20', 'active'),
(3, 2, '2023-11-10', '2023-11-10', '2024-02-10', 'completed'),
(4, 3, '2024-03-05', '2024-03-05', '2024-04-15', 'active'),
(5, 4, '2024-04-25', '2024-04-25', '2024-07-25', 'active');

-- ============================================
-- SAMPLE WORKOUT LOGS
-- ============================================

-- Member 1 (John Doe) - Recent workouts
INSERT INTO workout_log (member_id, exercise_id, workout_date, sets_completed, reps_completed, weight_used, duration_minutes, notes) VALUES
(1, 6, DATE_SUB(CURDATE(), INTERVAL 1 DAY), 3, 10, 135.0, 15, 'Felt strong today'),
(1, 7, DATE_SUB(CURDATE(), INTERVAL 1 DAY), 3, 12, 185.0, 20, 'Good form'),
(1, 1, DATE_SUB(CURDATE(), INTERVAL 2 DAY), 0, 0, 0, 30, 'Morning cardio'),
(1, 6, DATE_SUB(CURDATE(), INTERVAL 3 DAY), 3, 10, 135.0, 15, 'Standard workout'),
(1, 7, DATE_SUB(CURDATE(), INTERVAL 3 DAY), 3, 12, 185.0, 20, 'Increased weight'),
(1, 11, DATE_SUB(CURDATE(), INTERVAL 4 DAY), 3, 12, 30.0, 10, 'Arm day'),
(1, 1, DATE_SUB(CURDATE(), INTERVAL 5 DAY), 0, 0, 0, 25, 'Light cardio'),
(1, 6, DATE_SUB(CURDATE(), INTERVAL 6 DAY), 3, 10, 130.0, 15, 'Good session'),
(1, 7, DATE_SUB(CURDATE(), INTERVAL 7 DAY), 3, 12, 180.0, 20, 'Building strength');

-- Member 2 (Emily Wilson) - Weight loss focused
INSERT INTO workout_log (member_id, exercise_id, workout_date, sets_completed, reps_completed, weight_used, duration_minutes, notes) VALUES
(2, 1, DATE_SUB(CURDATE(), INTERVAL 1 DAY), 0, 0, 0, 30, 'Steady pace'),
(2, 2, DATE_SUB(CURDATE(), INTERVAL 2 DAY), 0, 0, 0, 25, 'High resistance'),
(2, 1, DATE_SUB(CURDATE(), INTERVAL 3 DAY), 0, 0, 0, 30, 'Interval training'),
(2, 4, DATE_SUB(CURDATE(), INTERVAL 4 DAY), 0, 0, 0, 20, 'Low impact'),
(2, 1, DATE_SUB(CURDATE(), INTERVAL 5 DAY), 0, 0, 0, 35, 'Increased time');

-- Member 3 (David Brown) - Advanced lifter
INSERT INTO workout_log (member_id, exercise_id, workout_date, sets_completed, reps_completed, weight_used, duration_minutes, notes) VALUES
(3, 8, DATE_SUB(CURDATE(), INTERVAL 1 DAY), 5, 5, 315.0, 25, 'PR attempt successful'),
(3, 7, DATE_SUB(CURDATE(), INTERVAL 1 DAY), 5, 5, 275.0, 20, 'Heavy squats'),
(3, 6, DATE_SUB(CURDATE(), INTERVAL 2 DAY), 5, 5, 225.0, 20, 'Bench press day'),
(3, 10, DATE_SUB(CURDATE(), INTERVAL 2 DAY), 4, 6, 185.0, 15, 'Shoulder work'),
(3, 9, DATE_SUB(CURDATE(), INTERVAL 3 DAY), 4, 8, 0, 15, 'Pull-up progression');

-- Member 4 (Jessica Taylor) - Yoga enthusiast
INSERT INTO workout_log (member_id, exercise_id, workout_date, sets_completed, reps_completed, weight_used, duration_minutes, notes) VALUES
(4, 15, DATE_SUB(CURDATE(), INTERVAL 1 DAY), 1, 1, 0, 45, 'Vinyasa flow'),
(4, 17, DATE_SUB(CURDATE(), INTERVAL 2 DAY), 1, 1, 0, 20, 'Deep stretching'),
(4, 15, DATE_SUB(CURDATE(), INTERVAL 3 DAY), 1, 1, 0, 60, 'Power yoga'),
(4, 16, DATE_SUB(CURDATE(), INTERVAL 4 DAY), 1, 1, 0, 30, 'Pilates core work');

-- Member 5 (Michael Anderson) - CrossFit
INSERT INTO workout_log (member_id, exercise_id, workout_date, sets_completed, reps_completed, weight_used, duration_minutes, notes) VALUES
(5, 5, DATE_SUB(CURDATE(), INTERVAL 1 DAY), 5, 100, 0, 15, 'Fast time'),
(5, 7, DATE_SUB(CURDATE(), INTERVAL 1 DAY), 5, 20, 135.0, 20, 'WOD complete'),
(5, 20, DATE_SUB(CURDATE(), INTERVAL 2 DAY), 10, 3, 0, 30, 'Boxing rounds');

-- ============================================
-- SAMPLE SESSIONS
-- ============================================

-- Upcoming sessions
INSERT INTO session (trainer_id, session_type, session_date, start_time, end_time, location, max_capacity, status) VALUES
-- Today's sessions
(1, 'personal_training', CURDATE(), '09:00:00', '10:00:00', 'Training Room 1', 1, 'scheduled'),
(2, 'yoga', CURDATE(), '10:00:00', '11:00:00', 'Yoga Studio', 15, 'scheduled'),
(3, 'crossfit', CURDATE(), '17:00:00', '18:00:00', 'CrossFit Zone', 12, 'scheduled'),
(1, 'group_class', CURDATE(), '18:00:00', '19:00:00', 'Main Gym', 20, 'scheduled'),

-- Tomorrow's sessions
(1, 'personal_training', DATE_ADD(CURDATE(), INTERVAL 1 DAY), '08:00:00', '09:00:00', 'Training Room 1', 1, 'scheduled'),
(2, 'yoga', DATE_ADD(CURDATE(), INTERVAL 1 DAY), '10:00:00', '11:00:00', 'Yoga Studio', 15, 'scheduled'),
(3, 'crossfit', DATE_ADD(CURDATE(), INTERVAL 1 DAY), '17:00:00', '18:00:00', 'CrossFit Zone', 12, 'scheduled'),
(1, 'group_class', DATE_ADD(CURDATE(), INTERVAL 1 DAY), '18:30:00', '19:30:00', 'Main Gym', 20, 'scheduled'),

-- Next week sessions
(1, 'personal_training', DATE_ADD(CURDATE(), INTERVAL 3 DAY), '09:00:00', '10:00:00', 'Training Room 1', 1, 'scheduled'),
(2, 'yoga', DATE_ADD(CURDATE(), INTERVAL 3 DAY), '10:00:00', '11:00:00', 'Yoga Studio', 15, 'scheduled'),
(3, 'crossfit', DATE_ADD(CURDATE(), INTERVAL 3 DAY), '17:00:00', '18:00:00', 'CrossFit Zone', 12, 'scheduled'),
(1, 'group_class', DATE_ADD(CURDATE(), INTERVAL 4 DAY), '18:00:00', '19:00:00', 'Main Gym', 20, 'scheduled'),
(2, 'yoga', DATE_ADD(CURDATE(), INTERVAL 5 DAY), '10:00:00', '11:00:00', 'Yoga Studio', 15, 'scheduled'),
(3, 'crossfit', DATE_ADD(CURDATE(), INTERVAL 5 DAY), '17:00:00', '18:00:00', 'CrossFit Zone', 12, 'scheduled'),

-- Past completed sessions
(1, 'personal_training', DATE_SUB(CURDATE(), INTERVAL 1 DAY), '09:00:00', '10:00:00', 'Training Room 1', 1, 'completed'),
(2, 'yoga', DATE_SUB(CURDATE(), INTERVAL 1 DAY), '10:00:00', '11:00:00', 'Yoga Studio', 15, 'completed'),
(3, 'crossfit', DATE_SUB(CURDATE(), INTERVAL 2 DAY), '17:00:00', '18:00:00', 'CrossFit Zone', 12, 'completed');

-- ============================================
-- SAMPLE BOOKINGS
-- ============================================

-- Upcoming bookings
INSERT INTO booking (session_id, member_id, status, attended, payment_status) VALUES
(1, 1, 'confirmed', FALSE, 'pending'),
(2, 4, 'confirmed', FALSE, 'paid'),
(3, 5, 'confirmed', FALSE, 'paid'),
(4, 2, 'confirmed', FALSE, 'pending'),
(5, 1, 'confirmed', FALSE, 'paid'),
(6, 4, 'confirmed', FALSE, 'paid'),
(7, 5, 'confirmed', FALSE, 'pending'),
(9, 1, 'confirmed', FALSE, 'paid'),
(11, 3, 'confirmed', FALSE, 'paid');

-- Past bookings (completed)
INSERT INTO booking (session_id, member_id, status, attended, payment_status) VALUES
(15, 1, 'completed', TRUE, 'paid'),
(16, 4, 'completed', TRUE, 'paid'),
(17, 5, 'completed', TRUE, 'paid');

-- Disable safe mode
SET SQL_SAFE_UPDATES = 0;

-- Now run your update
UPDATE session s
SET current_bookings = (
    SELECT COUNT(*)
    FROM booking b
    WHERE b.session_id = s.session_id
        AND b.status = 'confirmed'
);

-- Re-enable safe mode (optional)
SET SQL_SAFE_UPDATES = 1;

-- ============================================
-- SAMPLE PAYMENTS
-- ============================================

INSERT INTO payment (member_id, amount, payment_date, payment_method, payment_type, status, transaction_reference, description) VALUES
-- Membership payments
(1, 49.00, DATE_SUB(CURDATE(), INTERVAL 30 DAY), 'credit_card', 'membership', 'completed', 'TXN001', 'Premium Monthly Membership - January'),
(1, 49.00, CURDATE(), 'credit_card', 'membership', 'completed', 'TXN006', 'Premium Monthly Membership - February'),
(2, 29.00, DATE_SUB(CURDATE(), INTERVAL 25 DAY), 'debit_card', 'membership', 'completed', 'TXN002', 'Basic Monthly Membership'),
(3, 99.00, DATE_SUB(CURDATE(), INTERVAL 20 DAY), 'online', 'membership', 'completed', 'TXN003', 'VIP Monthly Membership'),
(4, 49.00, DATE_SUB(CURDATE(), INTERVAL 15 DAY), 'credit_card', 'membership', 'completed', 'TXN004', 'Premium Monthly Membership'),
(5, 29.00, DATE_SUB(CURDATE(), INTERVAL 10 DAY), 'cash', 'membership', 'completed', 'TXN005', 'Basic Monthly Membership'),

-- Session payments
(1, 50.00, DATE_SUB(CURDATE(), INTERVAL 5 DAY), 'credit_card', 'session', 'completed', 'TXN007', 'Personal Training Session'),
(3, 50.00, DATE_SUB(CURDATE(), INTERVAL 3 DAY), 'debit_card', 'session', 'completed', 'TXN008', 'Personal Training Session'),
(4, 20.00, DATE_SUB(CURDATE(), INTERVAL 2 DAY), 'online', 'session', 'completed', 'TXN009', 'Yoga Class'),
(5, 25.00, DATE_SUB(CURDATE(), INTERVAL 1 DAY), 'credit_card', 'session', 'completed', 'TXN010', 'CrossFit Session');

-- ============================================
-- SAMPLE NOTIFICATIONS
-- ============================================

-- Member notifications
INSERT INTO notification (user_id, title, message, notification_type, is_read, created_at) VALUES
(5, 'Booking Confirmed', CONCAT('Your booking for personal_training on ', DATE_FORMAT(CURDATE(), '%M %d, %Y'), ' at 09:00 AM has been confirmed.'), 'booking', FALSE, NOW()),
(5, 'Payment Received', 'Payment of $49.00 has been successfully processed.', 'payment', TRUE, DATE_SUB(NOW(), INTERVAL 1 DAY)),
(6, 'Booking Confirmed', 'Your booking for group_class has been confirmed.', 'booking', FALSE, DATE_SUB(NOW(), INTERVAL 2 HOUR)),
(7, 'Payment Received', 'Payment of $99.00 has been successfully processed.', 'payment', TRUE, DATE_SUB(NOW(), INTERVAL 1 DAY)),
(8, 'Booking Confirmed', 'Your yoga class booking is confirmed.', 'booking', FALSE, DATE_SUB(NOW(), INTERVAL 3 HOUR));

-- Admin notifications
INSERT INTO notification (user_id, title, message, notification_type, is_read, created_at) VALUES
(1, 'New Member Registration', 'A new member has registered: Michael Anderson', 'system', TRUE, DATE_SUB(NOW(), INTERVAL 10 DAY)),
(1, 'Low Session Capacity', CONCAT('Session on ', DATE_FORMAT(DATE_ADD(CURDATE(), INTERVAL 1 DAY), '%M %d, %Y'), ' is almost full.'), 'system', FALSE, DATE_SUB(NOW(), INTERVAL 1 HOUR));
-- ============================================
-- VERIFY DATA INTEGRITY
-- ============================================

-- Display summary
SELECT 'Database setup complete!' AS status;

SELECT 
    'Users' AS table_name,
    COUNT(*) AS record_count
FROM user
UNION ALL
SELECT 'Members', COUNT(*) FROM member
UNION ALL
SELECT 'Trainers', COUNT(*) FROM trainer
UNION ALL
SELECT 'Exercises', COUNT(*) FROM exercise
UNION ALL
SELECT 'Workout Plans', COUNT(*) FROM workout_plan
UNION ALL
SELECT 'Workout Logs', COUNT(*) FROM workout_log
UNION ALL
SELECT 'Sessions', COUNT(*) FROM session
UNION ALL
SELECT 'Bookings', COUNT(*) FROM booking
UNION ALL
SELECT 'Payments', COUNT(*) FROM payment
UNION ALL
SELECT 'Notifications', COUNT(*) FROM notification;

-- Display login credentials
SELECT '========== DEMO LOGIN CREDENTIALS ==========' AS info;
SELECT 
    'Admin Login' AS role,
    'admin@gym.com' AS email,
    'Admin123!' AS password
UNION ALL
SELECT 'Trainer Login', 'trainer1@gym.com', 'Trainer123!'
UNION ALL
SELECT 'Member Login', 'member1@email.com', 'Member123!';



-- ============================================
-- COMPLETE FIX FOR WORKOUT_PLAN TABLE
-- ============================================

-- Fix sp_get_trainer_workout_plans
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
    GROUP BY wp.plan_id, wp.name, wp.description, wp.difficulty, 
             wp.duration_weeks, wp.goal, wp.is_active, wp.created_date
    ORDER BY wp.created_date DESC;
END //

DELIMITER ;

-- Fix sp_get_workout_plan_by_id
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

-- Fix sp_get_all_workout_plans
DROP PROCEDURE IF EXISTS sp_get_all_workout_plans;

DELIMITER //

CREATE PROCEDURE sp_get_all_workout_plans()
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
        CONCAT(t.first_name, ' ', t.last_name) AS trainer_name,
        t.specialization,
        COUNT(DISTINCT wpe.exercise_id) AS total_exercises,
        COUNT(DISTINCT mwp.member_id) AS members_assigned
    FROM workout_plan wp
    JOIN trainer t ON wp.trainer_id = t.trainer_id
    LEFT JOIN workout_plan_exercise wpe ON wp.plan_id = wpe.plan_id
    LEFT JOIN member_workout_plan mwp ON wp.plan_id = mwp.plan_id AND mwp.is_active = TRUE
    WHERE wp.is_active = TRUE
    GROUP BY wp.plan_id, wp.name, wp.description, wp.difficulty, 
             wp.duration_weeks, wp.goal, wp.is_active, wp.created_date,
             t.first_name, t.last_name, t.specialization
    ORDER BY wp.created_date DESC;
END //

DELIMITER ;

-- Test the procedures
SELECT 'Testing procedures...' AS status;

CALL sp_get_trainer_workout_plans(1);

SELECT 'All procedures updated successfully!' AS status;

-- ============================================
-- FIX ALL WORKOUT PLAN PROCEDURES
-- Use created_by instead of trainer_id
-- ============================================

-- 1. Fix sp_get_trainer_workout_plans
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
        wp.created_by AS trainer_id,
        NOW() AS created_date,
        COUNT(DISTINCT wpe.exercise_id) AS total_exercises,
        COUNT(DISTINCT mwp.member_id) AS members_assigned
    FROM workout_plan wp
    LEFT JOIN workout_plan_exercise wpe ON wp.plan_id = wpe.plan_id
    LEFT JOIN member_workout_plan mwp ON wp.plan_id = mwp.plan_id AND mwp.is_active = TRUE
    WHERE wp.created_by = p_trainer_id
    GROUP BY wp.plan_id, wp.name, wp.description, wp.difficulty, 
             wp.duration_weeks, wp.goal, wp.is_active, wp.created_by
    ORDER BY wp.plan_id DESC;
END //

DELIMITER ;


-- 2. Fix sp_create_workout_plan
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
    INSERT INTO workout_plan (name, description, created_by, difficulty, duration_weeks, goal, is_active)
    VALUES (p_name, p_description, p_trainer_id, p_difficulty, p_duration_weeks, p_goal, TRUE);
    
    SELECT LAST_INSERT_ID() AS plan_id;
END //

DELIMITER ;


-- ============================================
-- DIAGNOSTIC: Check actual table structure
-- ============================================

-- 1. Show actual workout_plan table structure
DESCRIBE workout_plan;

-- 2. Show actual data and columns
SELECT * FROM workout_plan LIMIT 1;

-- 3. Show exact column names
SELECT COLUMN_NAME, DATA_TYPE 
FROM INFORMATION_SCHEMA.COLUMNS 
WHERE TABLE_SCHEMA = 'gym_management' 
  AND TABLE_NAME = 'workout_plan'
ORDER BY ORDINAL_POSITION;

-- 4. Show what's in the table
SELECT * FROM workout_plan;


-- 3. Fix sp_get_workout_plan_by_id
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
        wp.created_by AS trainer_id,
        wp.difficulty,
        wp.duration_weeks,
        wp.goal,
        wp.is_active,
        CONCAT(t.first_name, ' ', t.last_name) AS trainer_name
    FROM workout_plan wp
    JOIN trainer t ON wp.created_by = t.trainer_id
    WHERE wp.plan_id = p_plan_id;
END //

DELIMITER ;


-- 4. Fix sp_get_all_workout_plans
DROP PROCEDURE IF EXISTS sp_get_all_workout_plans;

DELIMITER //

CREATE PROCEDURE sp_get_all_workout_plans()
BEGIN
    SELECT 
        wp.plan_id,
        wp.name,
        wp.description,
        wp.difficulty,
        wp.duration_weeks,
        wp.goal,
        wp.is_active,
        wp.created_by AS trainer_id,
        CONCAT(t.first_name, ' ', t.last_name) AS trainer_name,
        t.specialization,
        COUNT(DISTINCT wpe.exercise_id) AS total_exercises,
        COUNT(DISTINCT mwp.member_id) AS members_assigned
    FROM workout_plan wp
    JOIN trainer t ON wp.created_by = t.trainer_id
    LEFT JOIN workout_plan_exercise wpe ON wp.plan_id = wpe.plan_id
    LEFT JOIN member_workout_plan mwp ON wp.plan_id = mwp.plan_id AND mwp.is_active = TRUE
    WHERE wp.is_active = TRUE
    GROUP BY wp.plan_id, wp.name, wp.description, wp.difficulty, 
             wp.duration_weeks, wp.goal, wp.is_active, wp.created_by,
             t.first_name, t.last_name, t.specialization
    ORDER BY wp.plan_id DESC;
END //

DELIMITER ;


-- 5. Keep other procedures as they are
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


-- Verify all procedures
SELECT 'All workout plan procedures updated successfully!' AS status;

-- Test
CALL sp_get_trainer_workout_plans(1);


-- ============================================
-- FIX ALL WORKOUT PLAN PROCEDURES
-- Using actual column: created_by_trainer_id
-- ============================================

-- 1. Fix sp_get_trainer_workout_plans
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
        wp.created_by_trainer_id AS trainer_id,
        COUNT(DISTINCT wpe.exercise_id) AS total_exercises,
        COUNT(DISTINCT mwp.member_id) AS members_assigned
    FROM workout_plan wp
    LEFT JOIN workout_plan_exercise wpe ON wp.plan_id = wpe.plan_id
    LEFT JOIN member_workout_plan mwp ON wp.plan_id = mwp.plan_id AND mwp.is_active = TRUE
    WHERE wp.created_by_trainer_id = p_trainer_id
    GROUP BY wp.plan_id, wp.name, wp.description, wp.difficulty, 
             wp.duration_weeks, wp.goal, wp.is_active, wp.created_date, wp.created_by_trainer_id
    ORDER BY wp.created_date DESC;
END //

DELIMITER ;


-- 2. Fix sp_create_workout_plan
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
    INSERT INTO workout_plan (name, description, created_by_trainer_id, difficulty, duration_weeks, goal, is_active, created_date)
    VALUES (p_name, p_description, p_trainer_id, p_difficulty, p_duration_weeks, p_goal, TRUE, NOW());
    
    SELECT LAST_INSERT_ID() AS plan_id;
END //

DELIMITER ;


-- 3. Fix sp_get_workout_plan_by_id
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
        wp.created_by_trainer_id AS trainer_id,
        wp.difficulty,
        wp.duration_weeks,
        wp.goal,
        wp.is_active,
        wp.created_date,
        CONCAT(t.first_name, ' ', t.last_name) AS trainer_name
    FROM workout_plan wp
    JOIN trainer t ON wp.created_by_trainer_id = t.trainer_id
    WHERE wp.plan_id = p_plan_id;
END //

DELIMITER ;


-- 4. Fix sp_get_all_workout_plans
DROP PROCEDURE IF EXISTS sp_get_all_workout_plans;

DELIMITER //

CREATE PROCEDURE sp_get_all_workout_plans()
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
        wp.created_by_trainer_id AS trainer_id,
        CONCAT(t.first_name, ' ', t.last_name) AS trainer_name,
        t.specialization,
        COUNT(DISTINCT wpe.exercise_id) AS total_exercises,
        COUNT(DISTINCT mwp.member_id) AS members_assigned
    FROM workout_plan wp
    JOIN trainer t ON wp.created_by_trainer_id = t.trainer_id
    LEFT JOIN workout_plan_exercise wpe ON wp.plan_id = wpe.plan_id
    LEFT JOIN member_workout_plan mwp ON wp.plan_id = mwp.plan_id AND mwp.is_active = TRUE
    WHERE wp.is_active = TRUE
    GROUP BY wp.plan_id, wp.name, wp.description, wp.difficulty, 
             wp.duration_weeks, wp.goal, wp.is_active, wp.created_date, wp.created_by_trainer_id,
             t.first_name, t.last_name, t.specialization
    ORDER BY wp.created_date DESC;
END //

DELIMITER ;


-- 5. Fix sp_update_workout_plan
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


-- 6. Fix sp_delete_workout_plan
DROP PROCEDURE IF EXISTS sp_delete_workout_plan;

DELIMITER //

CREATE PROCEDURE sp_delete_workout_plan(
    IN p_plan_id INT
)
BEGIN
    UPDATE workout_plan
    SET is_active = FALSE
    WHERE plan_id = p_plan_id;
    
    SELECT ROW_COUNT() AS affected_rows;
END //

DELIMITER ;


-- 7. Fix sp_get_plan_members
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


-- Test all procedures
SELECT '=== All workout plan procedures updated successfully! ===' AS status;

-- Test with trainer ID 1
CALL sp_get_trainer_workout_plans(1);


-- ============================================
-- FIX: Remove is_active from member_workout_plan joins
-- ============================================

-- 1. Fix sp_get_trainer_workout_plans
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
        wp.created_by_trainer_id AS trainer_id,
        COUNT(DISTINCT wpe.exercise_id) AS total_exercises,
        COUNT(DISTINCT mwp.member_id) AS members_assigned
    FROM workout_plan wp
    LEFT JOIN workout_plan_exercise wpe ON wp.plan_id = wpe.plan_id
    LEFT JOIN member_workout_plan mwp ON wp.plan_id = mwp.plan_id
    WHERE wp.created_by_trainer_id = p_trainer_id
    GROUP BY wp.plan_id, wp.name, wp.description, wp.difficulty, 
             wp.duration_weeks, wp.goal, wp.is_active, wp.created_date, wp.created_by_trainer_id
    ORDER BY wp.created_date DESC;
END //

DELIMITER ;


-- 2. Fix sp_get_all_workout_plans
DROP PROCEDURE IF EXISTS sp_get_all_workout_plans;

DELIMITER //

CREATE PROCEDURE sp_get_all_workout_plans()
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
        wp.created_by_trainer_id AS trainer_id,
        CONCAT(t.first_name, ' ', t.last_name) AS trainer_name,
        t.specialization,
        COUNT(DISTINCT wpe.exercise_id) AS total_exercises,
        COUNT(DISTINCT mwp.member_id) AS members_assigned
    FROM workout_plan wp
    JOIN trainer t ON wp.created_by_trainer_id = t.trainer_id
    LEFT JOIN workout_plan_exercise wpe ON wp.plan_id = wpe.plan_id
    LEFT JOIN member_workout_plan mwp ON wp.plan_id = mwp.plan_id
    WHERE wp.is_active = TRUE
    GROUP BY wp.plan_id, wp.name, wp.description, wp.difficulty, 
             wp.duration_weeks, wp.goal, wp.is_active, wp.created_date, wp.created_by_trainer_id,
             t.first_name, t.last_name, t.specialization
    ORDER BY wp.created_date DESC;
END //

DELIMITER ;


-- 3. Fix sp_get_plan_members (remove is_active filter)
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
    WHERE mwp.plan_id = p_plan_id;
END //

DELIMITER ;


-- Test the procedures
SELECT '=== All procedures fixed - is_active removed ===' AS status;

CALL sp_get_trainer_workout_plans(1);


-- Extra Data

SELECT 
    'member' AS table_name, MAX(member_id) AS max_id FROM member
UNION ALL SELECT 'trainer', MAX(trainer_id) FROM trainer
UNION ALL SELECT 'user', MAX(user_id) FROM user
UNION ALL SELECT 'exercise', MAX(exercise_id) FROM exercise
UNION ALL SELECT 'workout_plan', MAX(plan_id) FROM workout_plan
UNION ALL SELECT 'workout_plan_exercise', MAX(wp_exercise_id) FROM workout_plan_exercise
UNION ALL SELECT 'session', MAX(session_id) FROM session
UNION ALL SELECT 'booking', MAX(booking_id) FROM booking
UNION ALL SELECT 'payment', MAX(payment_id) FROM payment
UNION ALL SELECT 'workout_log', MAX(workout_log_id) FROM workout_log
UNION ALL SELECT 'member_progress', MAX(progress_id) FROM member_progress
UNION ALL SELECT 'member_workout_plan', MAX(member_plan_id) FROM member_workout_plan
UNION ALL SELECT 'exercise_completion', MAX(completion_id) FROM exercise_completion
UNION ALL SELECT 'exercise_personal_best', MAX(pb_id) FROM exercise_personal_best
UNION ALL SELECT 'session_conflict', MAX(conflict_id) FROM session_conflict
UNION ALL SELECT 'conflict_log', MAX(log_id) FROM conflict_log
UNION ALL SELECT 'booking_history', MAX(history_id) FROM booking_history
UNION ALL SELECT 'notification', MAX(notification_id) FROM notification
UNION ALL SELECT 'role', MAX(role_id) FROM role
