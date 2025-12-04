"""
Progress Operations
Business logic for member progress tracking.
"""

from core.base import BaseOperations


class ProgressOperations(BaseOperations):
    """Operations for progress tracking."""
    
    def __init__(self):
        super().__init__()
    
    def get_progress_summary(self, member_id):
        """Get progress summary for a member."""
        results = self.execute_procedure('sp_get_progress_summary', (member_id,))
        return results[0] if results else None
    
    def get_progress_over_time(self, member_id, days=30):
        """Get progress over time (daily breakdown)."""
        return self.execute_procedure('sp_get_progress_over_time', (member_id, days))
    
    def get_personal_bests(self, member_id):
        """Get personal bests for all exercises."""
        return self.execute_procedure('sp_get_personal_bests', (member_id,))
    
    def get_progress_chart_data(self, member_id, days=30):
        """Get data for progress charts."""
        return self.execute_procedure('sp_get_progress_chart_data', (member_id, days))