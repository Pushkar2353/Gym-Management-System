-- ============================================
-- GYM MANAGEMENT SYSTEM - SCHEMA CREATION
-- Complete Database Schema
-- ============================================

-- Drop database if exists (for clean setup)
DROP DATABASE IF EXISTS gym_management;
CREATE DATABASE gym_management;
USE gym_management;

-- ============================================
-- CORE TABLES
-- ============================================

-- User Roles Table
CREATE TABLE role (
    role_id INT PRIMARY KEY AUTO_INCREMENT,
    role_name VARCHAR(50) UNIQUE NOT NULL,
    description TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Insert default roles
INSERT INTO role (role_name, description) VALUES
('customer', 'Regular gym member'),
('trainer', 'Gym trainer/instructor'),
('admin', 'System administrator');

-- Users Table (Authentication)
CREATE TABLE user (
    user_id INT PRIMARY KEY AUTO_INCREMENT,
    email VARCHAR(100) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    role_id INT NOT NULL,
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    last_login TIMESTAMP NULL,
    FOREIGN KEY (role_id) REFERENCES role(role_id)
);

-- Members Table
CREATE TABLE member (
    member_id INT PRIMARY KEY AUTO_INCREMENT,
    user_id INT UNIQUE NOT NULL,
    first_name VARCHAR(50) NOT NULL,
    last_name VARCHAR(50) NOT NULL,
    phone VARCHAR(20) NOT NULL,
    date_of_birth DATE NOT NULL,
    membership_type ENUM('basic', 'premium', 'vip') DEFAULT 'basic',
    join_date DATE DEFAULT (CURRENT_DATE),
    status ENUM('active', 'inactive', 'suspended') DEFAULT 'active',
    emergency_contact_name VARCHAR(100),
    emergency_contact_phone VARCHAR(20),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES user(user_id) ON DELETE CASCADE
);

-- Trainers Table
CREATE TABLE trainer (
    trainer_id INT PRIMARY KEY AUTO_INCREMENT,
    user_id INT UNIQUE NOT NULL,
    first_name VARCHAR(50) NOT NULL,
    last_name VARCHAR(50) NOT NULL,
    phone VARCHAR(20) NOT NULL,
    qualification TEXT NOT NULL,
    specialization VARCHAR(100),
    hire_date DATE DEFAULT (CURRENT_DATE),
    salary DECIMAL(10,2),
    status ENUM('active', 'on_leave', 'inactive') DEFAULT 'active',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES user(user_id) ON DELETE CASCADE
);

-- ============================================
-- EXERCISE & WORKOUT TABLES
-- ============================================

-- Exercise Library
CREATE TABLE exercise (
    exercise_id INT PRIMARY KEY AUTO_INCREMENT,
    name VARCHAR(100) NOT NULL,
    description TEXT,
    category ENUM('cardio', 'strength', 'flexibility', 'sports') NOT NULL,
    muscle_group VARCHAR(50),
    difficulty_level ENUM('beginner', 'intermediate', 'advanced') DEFAULT 'beginner',
    calories_per_minute DECIMAL(5,2) DEFAULT 5.0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Workout Plans
CREATE TABLE workout_plan (
    plan_id INT PRIMARY KEY AUTO_INCREMENT,
    name VARCHAR(100) NOT NULL,
    description TEXT,
    created_by_trainer_id INT NOT NULL,
    difficulty ENUM('beginner', 'intermediate', 'advanced') DEFAULT 'beginner',
    duration_weeks INT DEFAULT 4,
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (created_by_trainer_id) REFERENCES trainer(trainer_id)
);

-- Workout Plan Exercises (Many-to-Many)
CREATE TABLE workout_plan_exercise (
    plan_exercise_id INT PRIMARY KEY AUTO_INCREMENT,
    plan_id INT NOT NULL,
    exercise_id INT NOT NULL,
    sets INT DEFAULT 3,
    reps INT DEFAULT 10,
    rest_seconds INT DEFAULT 60,
    notes TEXT,
    FOREIGN KEY (plan_id) REFERENCES workout_plan(plan_id) ON DELETE CASCADE,
    FOREIGN KEY (exercise_id) REFERENCES exercise(exercise_id)
);

-- Member Workout Plans Assignment
CREATE TABLE member_workout_plan (
    assignment_id INT PRIMARY KEY AUTO_INCREMENT,
    member_id INT NOT NULL,
    plan_id INT NOT NULL,
    assigned_date DATE DEFAULT (CURRENT_DATE),
    start_date DATE,
    end_date DATE,
    status ENUM('active', 'completed', 'cancelled') DEFAULT 'active',
    FOREIGN KEY (member_id) REFERENCES member(member_id) ON DELETE CASCADE,
    FOREIGN KEY (plan_id) REFERENCES workout_plan(plan_id)
);

-- Workout Logs
CREATE TABLE workout_log (
    log_id INT PRIMARY KEY AUTO_INCREMENT,
    member_id INT NOT NULL,
    exercise_id INT NOT NULL,
    workout_date DATE NOT NULL,
    sets_completed INT,
    reps_completed INT,
    weight_used DECIMAL(6,2),
    duration_minutes INT,
    calories_burned DECIMAL(7,2),
    notes TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (member_id) REFERENCES member(member_id) ON DELETE CASCADE,
    FOREIGN KEY (exercise_id) REFERENCES exercise(exercise_id)
);

-- ============================================
-- PROGRESS TRACKING TABLES
-- ============================================

-- Member Progress (Auto-calculated by triggers)
CREATE TABLE member_progress (
    progress_id INT PRIMARY KEY AUTO_INCREMENT,
    member_id INT UNIQUE NOT NULL,
    total_workouts INT DEFAULT 0,
    total_calories_burned DECIMAL(10,2) DEFAULT 0,
    current_streak_days INT DEFAULT 0,
    longest_streak_days INT DEFAULT 0,
    last_workout_date DATE,
    performance_score DECIMAL(5,2) DEFAULT 0,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (member_id) REFERENCES member(member_id) ON DELETE CASCADE
);

-- Exercise Personal Bests
CREATE TABLE exercise_personal_best (
    pb_id INT PRIMARY KEY AUTO_INCREMENT,
    member_id INT NOT NULL,
    exercise_id INT NOT NULL,
    best_weight DECIMAL(6,2),
    best_reps INT,
    best_duration_minutes INT,
    achieved_date DATE,
    FOREIGN KEY (member_id) REFERENCES member(member_id) ON DELETE CASCADE,
    FOREIGN KEY (exercise_id) REFERENCES exercise(exercise_id),
    UNIQUE KEY unique_member_exercise (member_id, exercise_id)
);

-- ============================================
-- SESSION & BOOKING TABLES
-- ============================================

-- Training Sessions
CREATE TABLE session (
    session_id INT PRIMARY KEY AUTO_INCREMENT,
    trainer_id INT NOT NULL,
    session_type ENUM('personal_training', 'group_class', 'yoga', 'crossfit', 'cardio') NOT NULL,
    session_date DATE NOT NULL,
    start_time TIME NOT NULL,
    end_time TIME NOT NULL,
    location VARCHAR(100),
    max_capacity INT DEFAULT 1,
    current_bookings INT DEFAULT 0,
    status ENUM('scheduled', 'in_progress', 'completed', 'cancelled') DEFAULT 'scheduled',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (trainer_id) REFERENCES trainer(trainer_id)
);

-- Session Bookings
CREATE TABLE booking (
    booking_id INT PRIMARY KEY AUTO_INCREMENT,
    session_id INT NOT NULL,
    member_id INT NOT NULL,
    booking_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    status ENUM('confirmed', 'cancelled', 'completed', 'no_show') DEFAULT 'confirmed',
    attended BOOLEAN DEFAULT FALSE,
    payment_status ENUM('pending', 'paid', 'refunded') DEFAULT 'pending',
    notes TEXT,
    FOREIGN KEY (session_id) REFERENCES session(session_id) ON DELETE CASCADE,
    FOREIGN KEY (member_id) REFERENCES member(member_id) ON DELETE CASCADE,
    UNIQUE KEY unique_session_member (session_id, member_id)
);

-- ============================================
-- PAYMENT TABLES
-- ============================================

-- Payments
CREATE TABLE payment (
    payment_id INT PRIMARY KEY AUTO_INCREMENT,
    member_id INT NOT NULL,
    amount DECIMAL(10,2) NOT NULL,
    payment_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    payment_method ENUM('cash', 'credit_card', 'debit_card', 'online') NOT NULL,
    payment_type ENUM('membership', 'session', 'other') DEFAULT 'membership',
    status ENUM('pending', 'completed', 'failed', 'refunded') DEFAULT 'completed',
    transaction_reference VARCHAR(100),
    description TEXT,
    FOREIGN KEY (member_id) REFERENCES member(member_id)
);

-- ============================================
-- CONFLICT & NOTIFICATION TABLES
-- ============================================

-- Session Conflicts (Auto-detected by triggers)
CREATE TABLE session_conflict (
    conflict_id INT PRIMARY KEY AUTO_INCREMENT,
    session_id_1 INT NOT NULL,
    session_id_2 INT NOT NULL,
    conflict_type ENUM('trainer_overlap', 'location_overlap', 'capacity_exceeded') NOT NULL,
    severity ENUM('low', 'medium', 'high') DEFAULT 'medium',
    detected_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    status ENUM('pending', 'resolved', 'ignored') DEFAULT 'pending',
    resolved_at TIMESTAMP NULL,
    resolved_by INT NULL,
    resolution_notes TEXT,
    FOREIGN KEY (session_id_1) REFERENCES session(session_id) ON DELETE CASCADE,
    FOREIGN KEY (session_id_2) REFERENCES session(session_id) ON DELETE CASCADE
);

-- Notifications
CREATE TABLE notification (
    notification_id INT PRIMARY KEY AUTO_INCREMENT,
    user_id INT NOT NULL,
    title VARCHAR(200) NOT NULL,
    message TEXT NOT NULL,
    notification_type ENUM('booking', 'payment', 'workout', 'system', 'conflict') NOT NULL,
    is_read BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES user(user_id) ON DELETE CASCADE
);

SET SQL_SAFE_UPDATES = 0;
-- Add the missing 'created_date' column to workout_plan table
ALTER TABLE workout_plan
ADD COLUMN created_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP AFTER is_active;

-- Update existing plans to have current timestamp
UPDATE workout_plan
SET created_date = NOW()
WHERE created_date IS NULL;

-- Verify the column was added
DESCRIBE workout_plan;

-- Check the data
SELECT plan_id, name, goal, is_active, created_date FROM workout_plan;

SET SQL_SAFE_UPDATES = 1;
-- ============================================
-- INDEXES FOR PERFORMANCE
-- ============================================

-- User indexes
CREATE INDEX idx_user_email ON user(email);
CREATE INDEX idx_user_role ON user(role_id);

-- Member indexes
CREATE INDEX idx_member_status ON member(status);
CREATE INDEX idx_member_membership ON member(membership_type);
CREATE INDEX idx_member_join_date ON member(join_date);

-- Workout log indexes
CREATE INDEX idx_workout_log_member ON workout_log(member_id);
CREATE INDEX idx_workout_log_date ON workout_log(workout_date);
CREATE INDEX idx_workout_log_exercise ON workout_log(exercise_id);

-- Session indexes
CREATE INDEX idx_session_trainer ON session(trainer_id);
CREATE INDEX idx_session_date ON session(session_date);
CREATE INDEX idx_session_status ON session(status);

-- Booking indexes
CREATE INDEX idx_booking_member ON booking(member_id);
CREATE INDEX idx_booking_session ON booking(session_id);
CREATE INDEX idx_booking_status ON booking(status);

-- Payment indexes
CREATE INDEX idx_payment_member ON payment(member_id);
CREATE INDEX idx_payment_date ON payment(payment_date);
CREATE INDEX idx_payment_status ON payment(status);

-- Notification indexes
CREATE INDEX idx_notification_user ON notification(user_id);
CREATE INDEX idx_notification_read ON notification(is_read);
CREATE INDEX idx_notification_created ON notification(created_at);


DESCRIBE payment;

-- Or get detailed info
SHOW CREATE TABLE payment;

-- ============================================
-- ADVANCED FEATURES: DATABASE SCHEMA UPDATES
-- ============================================

-- 1. Add progress tracking columns to member_workout_plan
ALTER TABLE member_workout_plan
ADD COLUMN progress_percentage DECIMAL(5,2) DEFAULT 0.00 AFTER plan_id,
ADD COLUMN completion_status ENUM('not_started', 'in_progress', 'completed') DEFAULT 'not_started' AFTER progress_percentage,
ADD COLUMN started_date TIMESTAMP NULL AFTER completion_status,
ADD COLUMN completed_date TIMESTAMP NULL AFTER started_date,
ADD COLUMN last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP AFTER completed_date;

-- 2. Create exercise_completion tracking table
CREATE TABLE IF NOT EXISTS exercise_completion (
    completion_id INT PRIMARY KEY AUTO_INCREMENT,
    member_id INT NOT NULL,
    plan_id INT NOT NULL,
    exercise_id INT NOT NULL,
    completed_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    workout_log_id INT,
    INDEX idx_member_plan (member_id, plan_id),
    INDEX idx_exercise (exercise_id),
    FOREIGN KEY (member_id) REFERENCES member(member_id) ON DELETE CASCADE,
    FOREIGN KEY (plan_id) REFERENCES workout_plan(plan_id) ON DELETE CASCADE,
    FOREIGN KEY (workout_log_id) REFERENCES workout_log(log_id) ON DELETE SET NULL
);

-- 3. Create conflict_log table for tracking scheduling conflicts
CREATE TABLE IF NOT EXISTS conflict_log (
    conflict_id INT PRIMARY KEY AUTO_INCREMENT,
    conflict_type ENUM('double_booking', 'trainer_unavailable', 'capacity_exceeded', 'member_conflict') NOT NULL,
    session_id INT,
    trainer_id INT,
    member_id INT,
    conflict_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    resolution_status ENUM('pending', 'resolved', 'escalated') DEFAULT 'pending',
    resolution_details TEXT,
    resolved_date TIMESTAMP NULL,
    resolved_by INT,
    INDEX idx_status (resolution_status),
    INDEX idx_session (session_id),
    INDEX idx_trainer (trainer_id),
    FOREIGN KEY (session_id) REFERENCES session(session_id) ON DELETE SET NULL,
    FOREIGN KEY (trainer_id) REFERENCES trainer(trainer_id) ON DELETE SET NULL,
    FOREIGN KEY (member_id) REFERENCES member(member_id) ON DELETE SET NULL
);

-- 4. Create trainer_availability table
CREATE TABLE IF NOT EXISTS trainer_availability (
    availability_id INT PRIMARY KEY AUTO_INCREMENT,
    trainer_id INT NOT NULL,
    day_of_week ENUM('monday', 'tuesday', 'wednesday', 'thursday', 'friday', 'saturday', 'sunday') NOT NULL,
    start_time TIME NOT NULL,
    end_time TIME NOT NULL,
    is_available BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_trainer (trainer_id),
    FOREIGN KEY (trainer_id) REFERENCES trainer(trainer_id) ON DELETE CASCADE
);

-- 5. Create booking_history for demand forecasting
CREATE TABLE IF NOT EXISTS booking_history (
    history_id INT PRIMARY KEY AUTO_INCREMENT,
    session_id INT,
    trainer_id INT,
    session_type VARCHAR(50),
    session_date DATE,
    start_time TIME,
    booking_count INT DEFAULT 0,
    capacity INT,
    utilization_rate DECIMAL(5,2),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_date (session_date),
    INDEX idx_trainer (trainer_id),
    INDEX idx_type (session_type)
);

-- 6. Add member priority column
ALTER TABLE member
ADD COLUMN priority_score INT DEFAULT 50 AFTER membership_type,
ADD COLUMN loyalty_points INT DEFAULT 0 AFTER priority_score;

-- Update priority scores based on membership type

SET SQL_SAFE_UPDATES = 0;

UPDATE member 
SET priority_score = CASE 
    WHEN membership_type = 'vip' THEN 100
    WHEN membership_type = 'premium' THEN 75
    WHEN membership_type = 'basic' THEN 50
    ELSE 50
END;
SET SQL_SAFE_UPDATES = 1;


-- 7. Insert sample trainer availability (Mon-Fri, 9 AM - 6 PM)
INSERT INTO trainer_availability (trainer_id, day_of_week, start_time, end_time, is_available)
SELECT 
    t.trainer_id,
    day,
    '09:00:00',
    '18:00:00',
    TRUE
FROM trainer t
CROSS JOIN (
    SELECT 'monday' as day UNION ALL
    SELECT 'tuesday' UNION ALL
    SELECT 'wednesday' UNION ALL
    SELECT 'thursday' UNION ALL
    SELECT 'friday'
) days
WHERE t.status = 'active'
ON DUPLICATE KEY UPDATE is_available = is_available;

-- Success message
SELECT 'Database schema updated successfully for advanced features!' AS status;

SHOW TABLES;

SELECT 
    table_name,
    column_name,
    ordinal_position,
    data_type,
    character_maximum_length,
    is_nullable,
    column_key,
    extra,
    column_default
FROM information_schema.columns
WHERE table_schema = DATABASE()
ORDER BY table_name, ordinal_position;

SELECT 
    table_name,
    column_name,
    column_type
FROM information_schema.columns
WHERE table_schema = 'gym_management'
  AND column_type LIKE 'enum%';


-- Create waitlist table
CREATE TABLE IF NOT EXISTS session_waitlist (
    waitlist_id INT PRIMARY KEY AUTO_INCREMENT,
    session_id INT NOT NULL,
    member_id INT NOT NULL,
    join_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    position INT NOT NULL,
    status ENUM('waiting', 'notified', 'expired') DEFAULT 'waiting',
    notified_date TIMESTAMP NULL,
    INDEX idx_session (session_id),
    INDEX idx_member (member_id),
    INDEX idx_status (status),
    FOREIGN KEY (session_id) REFERENCES session(session_id) ON DELETE CASCADE,
    FOREIGN KEY (member_id) REFERENCES member(member_id) ON DELETE CASCADE,
    UNIQUE KEY unique_member_session (member_id, session_id)
);

-- Success message
SELECT 'Waitlist table created successfully!' AS status;
