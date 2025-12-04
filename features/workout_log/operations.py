"""
Workout Log Operations
Business logic for workout logging.
"""

from core.base import BaseOperations
from datetime import date


class WorkoutLogOperations(BaseOperations):
    """Operations for workout logging."""
    
    def __init__(self):
        super().__init__()
    
    def log_workout(self, member_id, exercise_id, workout_date=None, 
                    sets=None, reps=None, weight=None, duration=None, 
                    calories=None, notes=None):
        """Log a workout."""
        if workout_date is None:
            workout_date = date.today()
        
        return self.execute_procedure(
            'sp_log_workout',
            (member_id, exercise_id, workout_date, sets, reps, weight, 
             duration, calories, notes)
        )
    
    def get_workout_history(self, member_id, days_back=30):
        """Get workout history for a member."""
        return self.execute_procedure(
            'sp_get_workout_history',
            (member_id, days_back)
        )
    
    def get_todays_workouts(self, member_id):
        """Get today's workouts for a member."""
        return self.execute_procedure('sp_get_todays_workouts', (member_id,))
    
    def delete_workout_log(self, log_id, member_id):
        """Delete a workout log entry."""
        return self.execute_procedure('sp_delete_workout_log', (log_id, member_id))
    
    def get_workout_summary(self, member_id, days_back=7):
        """Get workout summary statistics."""
        query = """
        SELECT 
            COUNT(DISTINCT workout_date) AS workout_days,
            COUNT(*) AS total_exercises,
            SUM(sets_completed) AS total_sets,
            SUM(calories_burned) AS total_calories
        FROM workout_log
        WHERE member_id = %s
            AND workout_date >= DATE_SUB(CURDATE(), INTERVAL %s DAY)
        """
        
        results = self.execute_query(query, (member_id, days_back))
        return results[0] if results else None