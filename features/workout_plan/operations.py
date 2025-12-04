"""
Workout Plan Operations
Business logic for workout plan management.
"""

from core.base import BaseOperations


class WorkoutPlanOperations(BaseOperations):
    """Operations for workout plan management."""
    
    def get_all_plans(self):
        """Get all workout plans."""
        result = self.execute_procedure('sp_get_all_workout_plans', ())
        return result
    
    def get_member_workout_plans(self, member_id):
        """Get workout plans for a specific member."""
        result = self.execute_procedure('sp_get_member_workout_plans', (member_id,))
        return result
    
    def get_plan_exercises(self, plan_id):
        """Get exercises in a workout plan."""
        result = self.execute_procedure('sp_get_workout_plan_exercises', (plan_id,))
        return result
    
    def get_trainer_workout_plans(self, trainer_id):
        """Get workout plans created by a specific trainer."""
        result = self.execute_procedure('sp_get_trainer_workout_plans', (trainer_id,))
        return result
    
    def create_workout_plan(self, trainer_id, name, description, difficulty, duration_weeks, goal):
        """Create new workout plan - FIXED with correct column."""
        query = """
        INSERT INTO workout_plan (created_by_trainer_id, name, description, difficulty, duration_weeks, goal, is_active, created_date)
        VALUES (%s, %s, %s, %s, %s, %s, TRUE, NOW())
        """
        result = self.execute_query(query, (trainer_id, name, description, difficulty, duration_weeks, goal), fetch=False, get_lastrowid=True)
        return result
    
    def create_plan(self, name, description, trainer_id, difficulty, duration_weeks, goal):
        """Create new workout plan (alias method)."""
        return self.create_workout_plan(trainer_id, name, description, difficulty, duration_weeks, goal)
    
    def get_plan_by_id(self, plan_id):
        """Get workout plan by ID."""
        result = self.execute_procedure('sp_get_workout_plan_by_id', (plan_id,))
        return result[0] if result else None
    
    def update_plan(self, plan_id, name, description, difficulty, duration_weeks, goal):
        """Update workout plan."""
        result = self.execute_procedure(
            'sp_update_workout_plan',
            (plan_id, name, description, difficulty, duration_weeks, goal)
        )
        return result
    
    def delete_plan(self, plan_id):
        """Delete workout plan (set inactive)."""
        result = self.execute_procedure('sp_delete_workout_plan', (plan_id,))
        return result
    
    def get_plan_members(self, plan_id):
        """Get members assigned to a plan."""
        result = self.execute_procedure('sp_get_plan_members', (plan_id,))
        return result