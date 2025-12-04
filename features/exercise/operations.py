"""
Exercise Operations
Business logic for exercise library.
"""

from core.base import BaseOperations


class ExerciseOperations(BaseOperations):
    """Operations for exercise management."""
    
    def __init__(self):
        super().__init__()
    
    def get_all_exercises(self):
        """Get all exercises."""
        return self.execute_procedure('sp_get_all_exercises', ())
    
    def get_exercises_by_category(self, category):
        """Get exercises by category."""
        return self.execute_procedure('sp_get_exercises_by_category', (category,))
    
    def get_exercise(self, exercise_id):
        """Get exercise by ID."""
        results = self.execute_procedure('sp_get_exercise_by_id', (exercise_id,))
        return results[0] if results else None
    
    def get_exercise_categories(self):
        """Get all exercise categories."""
        query = "SELECT DISTINCT category FROM exercise ORDER BY category"
        results = self.execute_query(query)
        return [row['category'] for row in results]
    
    def search_exercises(self, search_term):
        """Search exercises by name."""
        query = """
        SELECT 
            exercise_id,
            name,
            description,
            category,
            muscle_group,
            difficulty_level
        FROM exercise
        WHERE name LIKE %s
            OR description LIKE %s
            OR muscle_group LIKE %s
        ORDER BY name
        """
        
        search_pattern = f"%{search_term}%"
        return self.execute_query(query, (search_pattern, search_pattern, search_pattern))