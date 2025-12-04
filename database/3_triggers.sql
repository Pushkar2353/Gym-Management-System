-- ============================================
-- GYM MANAGEMENT SYSTEM - TRIGGERS
-- Automated Database Operations
-- ============================================

USE gym_management;

-- ============================================
-- MEMBER PROGRESS TRIGGERS
-- ============================================

-- Initialize member progress when member created
DELIMITER //
CREATE TRIGGER trg_member_after_insert
AFTER INSERT ON member
FOR EACH ROW
BEGIN
    INSERT INTO member_progress (member_id)
    VALUES (NEW.member_id);
END//
DELIMITER ;

-- Update member progress after workout log
DELIMITER //
CREATE TRIGGER trg_workout_log_after_insert
AFTER INSERT ON workout_log
FOR EACH ROW
BEGIN
    DECLARE v_total_workouts INT;
    DECLARE v_total_calories DECIMAL(10,2);
    DECLARE v_last_workout DATE;
    DECLARE v_streak INT;
    DECLARE v_longest_streak INT;
    DECLARE v_performance_score DECIMAL(5,2);
    
    -- Get current progress data
    SELECT 
        total_workouts,
        total_calories_burned,
        last_workout_date,
        current_streak_days,
        longest_streak_days
    INTO 
        v_total_workouts,
        v_total_calories,
        v_last_workout,
        v_streak,
        v_longest_streak
    FROM member_progress
    WHERE member_id = NEW.member_id;
    
    -- Calculate new streak
    IF v_last_workout IS NULL THEN
        SET v_streak = 1;
    ELSEIF DATEDIFF(NEW.workout_date, v_last_workout) = 1 THEN
        SET v_streak = v_streak + 1;
    ELSEIF NEW.workout_date = v_last_workout THEN
        SET v_streak = v_streak; -- Same day, don't change streak
    ELSE
        SET v_streak = 1; -- Streak broken
    END IF;
    
    -- Update longest streak if needed
    IF v_streak > v_longest_streak THEN
        SET v_longest_streak = v_streak;
    END IF;
    
    -- Calculate performance score (0-100)
    -- Based on: workout frequency (40%), calories (30%), streak (30%)
    SET v_performance_score = LEAST(100, (
        (LEAST(v_total_workouts + 1, 100) * 0.4) +
        (LEAST((v_total_calories + COALESCE(NEW.calories_burned, 0)) / 100, 100) * 0.3) +
        (LEAST(v_streak * 5, 100) * 0.3)
    ));
    
    -- Update member progress
    UPDATE member_progress
    SET 
        total_workouts = total_workouts + 1,
        total_calories_burned = total_calories_burned + COALESCE(NEW.calories_burned, 0),
        last_workout_date = NEW.workout_date,
        current_streak_days = v_streak,
        longest_streak_days = v_longest_streak,
        performance_score = v_performance_score,
        updated_at = NOW()
    WHERE member_id = NEW.member_id;
    
    -- Update or insert personal best for this exercise
    INSERT INTO exercise_personal_best (
        member_id, 
        exercise_id, 
        best_weight, 
        best_reps, 
        best_duration_minutes,
        achieved_date
    )
    VALUES (
        NEW.member_id,
        NEW.exercise_id,
        NEW.weight_used,
        NEW.reps_completed,
        NEW.duration_minutes,
        NEW.workout_date
    )
    ON DUPLICATE KEY UPDATE
        best_weight = CASE 
            WHEN NEW.weight_used > best_weight THEN NEW.weight_used 
            ELSE best_weight 
        END,
        best_reps = CASE 
            WHEN NEW.reps_completed > best_reps THEN NEW.reps_completed 
            ELSE best_reps 
        END,
        best_duration_minutes = CASE 
            WHEN NEW.duration_minutes > best_duration_minutes THEN NEW.duration_minutes 
            ELSE best_duration_minutes 
        END,
        achieved_date = CASE 
            WHEN NEW.weight_used > best_weight 
                OR NEW.reps_completed > best_reps 
                OR NEW.duration_minutes > best_duration_minutes 
            THEN NEW.workout_date 
            ELSE achieved_date 
        END;
END//
DELIMITER ;

-- Calculate calories if not provided
DELIMITER //
CREATE TRIGGER trg_workout_log_before_insert
BEFORE INSERT ON workout_log
FOR EACH ROW
BEGIN
    DECLARE v_calories_per_min DECIMAL(5,2);
    
    -- If calories not provided, calculate based on exercise
    IF NEW.calories_burned IS NULL OR NEW.calories_burned = 0 THEN
        SELECT calories_per_minute INTO v_calories_per_min
        FROM exercise
        WHERE exercise_id = NEW.exercise_id;
        
        IF NEW.duration_minutes IS NOT NULL AND NEW.duration_minutes > 0 THEN
            SET NEW.calories_burned = v_calories_per_min * NEW.duration_minutes;
        ELSE
            -- Default estimate: 5 calories per set
            SET NEW.calories_burned = COALESCE(NEW.sets_completed, 0) * 5;
        END IF;
    END IF;
END//
DELIMITER ;

-- ============================================
-- SESSION BOOKING TRIGGERS
-- ============================================

-- Update session current_bookings when booking created
DELIMITER //
CREATE TRIGGER trg_booking_after_insert
AFTER INSERT ON booking
FOR EACH ROW
BEGIN
    DECLARE v_max_capacity INT;
    DECLARE v_current_bookings INT;
    
    -- Only count confirmed bookings
    IF NEW.status = 'confirmed' THEN
        UPDATE session
        SET current_bookings = current_bookings + 1
        WHERE session_id = NEW.session_id;
        
        -- Check if session is now full
        SELECT max_capacity, current_bookings 
        INTO v_max_capacity, v_current_bookings
        FROM session
        WHERE session_id = NEW.session_id;
        
        -- Create notification for member
        INSERT INTO notification (user_id, title, message, notification_type)
        SELECT 
            u.user_id,
            'Booking Confirmed',
            CONCAT('Your booking for ', s.session_type, ' on ', 
                   DATE_FORMAT(s.session_date, '%M %d, %Y'), ' at ', 
                   TIME_FORMAT(s.start_time, '%h:%i %p'), ' has been confirmed.'),
            'booking'
        FROM session s
        JOIN member m ON m.member_id = NEW.member_id
        JOIN user u ON u.user_id = m.user_id
        WHERE s.session_id = NEW.session_id;
    END IF;
END//
DELIMITER ;

-- Update session current_bookings when booking cancelled
DELIMITER //
CREATE TRIGGER trg_booking_after_update
AFTER UPDATE ON booking
FOR EACH ROW
BEGIN
    -- If booking changed from confirmed to cancelled
    IF OLD.status = 'confirmed' AND NEW.status = 'cancelled' THEN
        UPDATE session
        SET current_bookings = GREATEST(0, current_bookings - 1)
        WHERE session_id = NEW.session_id;
        
        -- Create notification for member
        INSERT INTO notification (user_id, title, message, notification_type)
        SELECT 
            u.user_id,
            'Booking Cancelled',
            CONCAT('Your booking for session on ', 
                   DATE_FORMAT(s.session_date, '%M %d, %Y'), 
                   ' has been cancelled.'),
            'booking'
        FROM session s
        JOIN member m ON m.member_id = NEW.member_id
        JOIN user u ON u.user_id = m.user_id
        WHERE s.session_id = NEW.session_id;
    END IF;
    
    -- If booking changed from cancelled to confirmed
    IF OLD.status = 'cancelled' AND NEW.status = 'confirmed' THEN
        UPDATE session
        SET current_bookings = current_bookings + 1
        WHERE session_id = NEW.session_id;
    END IF;
END//
DELIMITER ;

-- Validate booking doesn't exceed capacity
DELIMITER //
CREATE TRIGGER trg_booking_before_insert
BEFORE INSERT ON booking
FOR EACH ROW
BEGIN
    DECLARE v_max_capacity INT;
    DECLARE v_current_bookings INT;
    
    SELECT max_capacity, current_bookings 
    INTO v_max_capacity, v_current_bookings
    FROM session
    WHERE session_id = NEW.session_id;
    
    IF NEW.status = 'confirmed' AND v_current_bookings >= v_max_capacity THEN
        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = 'Session is already at maximum capacity';
    END IF;
END//
DELIMITER ;

-- ============================================
-- SESSION CONFLICT DETECTION TRIGGERS
-- ============================================

-- Detect conflicts when session created or updated
DELIMITER //
CREATE TRIGGER trg_session_after_insert
AFTER INSERT ON session
FOR EACH ROW
BEGIN
    -- Check for trainer time conflicts
    INSERT INTO session_conflict (
        session_id_1, 
        session_id_2, 
        conflict_type, 
        severity
    )
    SELECT 
        NEW.session_id,
        s.session_id,
        'trainer_overlap',
        'high'
    FROM session s
    WHERE s.session_id != NEW.session_id
        AND s.trainer_id = NEW.trainer_id
        AND s.session_date = NEW.session_date
        AND s.status IN ('scheduled', 'in_progress')
        AND (
            (NEW.start_time BETWEEN s.start_time AND s.end_time) OR
            (NEW.end_time BETWEEN s.start_time AND s.end_time) OR
            (s.start_time BETWEEN NEW.start_time AND NEW.end_time)
        );
    
    -- Check for location conflicts
    INSERT INTO session_conflict (
        session_id_1, 
        session_id_2, 
        conflict_type, 
        severity
    )
    SELECT 
        NEW.session_id,
        s.session_id,
        'location_overlap',
        'medium'
    FROM session s
    WHERE s.session_id != NEW.session_id
        AND s.location = NEW.location
        AND s.session_date = NEW.session_date
        AND s.status IN ('scheduled', 'in_progress')
        AND (
            (NEW.start_time BETWEEN s.start_time AND s.end_time) OR
            (NEW.end_time BETWEEN s.start_time AND s.end_time) OR
            (s.start_time BETWEEN NEW.start_time AND NEW.end_time)
        )
        AND NOT EXISTS (
            SELECT 1 FROM session_conflict sc
            WHERE (sc.session_id_1 = NEW.session_id AND sc.session_id_2 = s.session_id)
               OR (sc.session_id_1 = s.session_id AND sc.session_id_2 = NEW.session_id)
        );
    
    -- Notify admin if conflicts detected
    IF EXISTS (
        SELECT 1 FROM session_conflict 
        WHERE session_id_1 = NEW.session_id 
           OR session_id_2 = NEW.session_id
    ) THEN
        INSERT INTO notification (user_id, title, message, notification_type)
        SELECT 
            u.user_id,
            'Session Conflict Detected',
            CONCAT('A new session conflict has been detected for session on ',
                   DATE_FORMAT(NEW.session_date, '%M %d, %Y'), ' at ',
                   TIME_FORMAT(NEW.start_time, '%h:%i %p')),
            'conflict'
        FROM user u
        JOIN role r ON u.role_id = r.role_id
        WHERE r.role_name = 'admin' AND u.is_active = TRUE;
    END IF;
END//
DELIMITER ;

-- ============================================
-- PAYMENT TRIGGERS
-- ============================================

-- Create payment notification
DELIMITER //
CREATE TRIGGER trg_payment_after_insert
AFTER INSERT ON payment
FOR EACH ROW
BEGIN
    IF NEW.status = 'completed' THEN
        INSERT INTO notification (user_id, title, message, notification_type)
        SELECT 
            u.user_id,
            'Payment Received',
            CONCAT('Payment of $', FORMAT(NEW.amount, 2), 
                   ' has been successfully processed. Transaction: ', 
                   COALESCE(NEW.transaction_reference, 'N/A')),
            'payment'
        FROM member m
        JOIN user u ON m.user_id = u.user_id
        WHERE m.member_id = NEW.member_id;
    END IF;
END//
DELIMITER ;

-- ============================================
-- USER LAST LOGIN UPDATE
-- ============================================

DELIMITER //
CREATE TRIGGER trg_user_login_update
BEFORE UPDATE ON user
FOR EACH ROW
BEGIN
    -- This trigger would be called from the application
    -- when a user logs in successfully
    IF NEW.last_login IS NOT NULL AND NEW.last_login != OLD.last_login THEN
        SET NEW.last_login = NOW();
    END IF;
END//
DELIMITER ;