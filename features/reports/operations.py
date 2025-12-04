"""
Report Operations
Business logic for reports and analytics.
"""

from core.base import BaseOperations


class ReportOperations(BaseOperations):
    """Operations for reports and analytics."""
    
    def __init__(self):
        super().__init__()
    
    def get_dashboard_summary(self):
        """Get dashboard summary statistics."""
        results = self.execute_procedure('sp_get_dashboard_summary', ())
        return results[0] if results else None
    
    def get_member_activity_report(self):
        """Get member activity report."""
        return self.execute_procedure('sp_get_member_activity_report', ())
    
    def get_revenue_report(self):
        """Get revenue report."""
        return self.execute_procedure('sp_get_revenue_report', ())
    
    def get_trainer_performance_report(self):
        """Get trainer performance report."""
        return self.execute_procedure('sp_get_trainer_performance_report', ())
    
    def get_session_utilization_report(self):
        """Get session utilization report."""
        return self.execute_procedure('sp_get_session_utilization_report', ())
    
    def get_member_progress_report(self):
        """Get member progress report."""
        return self.execute_procedure('sp_get_member_progress_report', ())