"""
Workout Log Validators
Validation rules for workout log data.
"""

from core.utils import safe_int, safe_float


class WorkoutLogValidators:
    """Validators for workout log operations."""
    
    @staticmethod
    def validate_workout_log(exercise_id, sets=None, reps=None, weight=None, 
                            duration=None):
        """Validate workout log data."""
        errors = []
        
        # Exercise ID is required
        if not exercise_id:
            errors.append("Exercise is required")
        
        # At least one metric should be provided
        if not any([sets, reps, weight, duration]):
            errors.append("Please provide at least one workout metric (sets, reps, weight, or duration)")
        
        # Validate numeric values
        if sets is not None and safe_int(sets) <= 0:
            errors.append("Sets must be a positive number")
        
        if reps is not None and safe_int(reps) <= 0:
            errors.append("Reps must be a positive number")
        
        if weight is not None and safe_float(weight) < 0:
            errors.append("Weight cannot be negative")
        
        if duration is not None and safe_int(duration) <= 0:
            errors.append("Duration must be a positive number")
        
        return errors