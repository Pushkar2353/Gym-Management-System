"""
Session Validators
Validation rules for session data.
"""

from datetime import datetime, time


class SessionValidators:
    """Validators for session operations."""
    
    @staticmethod
    def validate_session(trainer_id, session_type, session_date, 
                        start_time, end_time, max_capacity):
        """Validate session data."""
        errors = []
        
        # Trainer ID required
        if not trainer_id:
            errors.append("Trainer is required")
        
        # Session type validation
        valid_types = ['personal_training', 'group_class', 'yoga', 'crossfit', 'cardio']
        if session_type not in valid_types:
            errors.append(f"Invalid session type")
        
        # Date validation
        if not session_date:
            errors.append("Session date is required")
        
        # Time validation
        if not start_time or not end_time:
            errors.append("Start and end times are required")
        elif start_time >= end_time:
            errors.append("End time must be after start time")
        
        # Capacity validation
        if max_capacity is None or max_capacity <= 0:
            errors.append("Max capacity must be a positive number")
        elif max_capacity > 30:
            errors.append("Max capacity cannot exceed 30")
        
        return errors