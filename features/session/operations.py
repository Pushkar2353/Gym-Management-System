"""
Session Operations
Business logic for session management.
"""

from core.base import BaseOperations


class SessionOperations(BaseOperations):
    """Operations for session management."""
    
    def create_session(self, trainer_id, session_type, session_date, start_time, end_time, location, max_capacity):
        """Create a new session."""
        result = self.execute_procedure(
            'sp_create_session',
            (trainer_id, session_type, session_date, start_time, end_time, location, max_capacity)
        )
        return result
    
    def get_available_sessions(self, days_ahead=14):
        """Get all upcoming sessions (including full ones for waitlist)."""
        query = """
        SELECT 
            s.session_id,
            s.session_type,
            s.session_date,
            s.start_time,
            s.end_time,
            s.location,
            s.max_capacity,
            s.current_bookings,
            (s.max_capacity - s.current_bookings) AS available_spots,
            CONCAT(t.first_name, ' ', t.last_name) AS trainer_name,
            t.specialization
        FROM session s
        JOIN trainer t ON s.trainer_id = t.trainer_id
        WHERE s.session_date BETWEEN CURDATE() AND DATE_ADD(CURDATE(), INTERVAL %s DAY)
            AND s.status = 'scheduled'
        ORDER BY s.session_date, s.start_time
        """
        
        return self.execute_query(query, (days_ahead,))
    
    def get_trainer_sessions(self, trainer_id, days_ahead=30):
        """Get all sessions for a specific trainer."""
        result = self.execute_procedure('sp_get_trainer_sessions', (trainer_id, days_ahead))
        return result
    
    def cancel_session(self, session_id):
        """Cancel a session."""
        result = self.execute_procedure('sp_cancel_session', (session_id,))
        return result
    
    def get_session_details(self, session_id):
        """Get details of a specific session."""
        query = """
        SELECT 
            s.session_id,
            s.trainer_id,
            s.session_type,
            s.session_date,
            s.start_time,
            s.end_time,
            s.location,
            s.max_capacity,
            s.current_bookings,
            s.status,
            CONCAT(t.first_name, ' ', t.last_name) AS trainer_name,
            t.specialization
        FROM session s
        JOIN trainer t ON s.trainer_id = t.trainer_id
        WHERE s.session_id = %s
        """
        result = self.execute_query(query, (session_id,))
        return result[0] if result else None
    
    def get_todays_sessions(self):
        """Get today's sessions."""
        query = """
        SELECT 
            s.session_id,
            s.trainer_id,
            s.session_type,
            s.session_date,
            s.start_time,
            s.end_time,
            s.location,
            s.max_capacity,
            s.current_bookings,
            s.status,
            CONCAT(t.first_name, ' ', t.last_name) AS trainer_name
        FROM session s
        JOIN trainer t ON s.trainer_id = t.trainer_id
        WHERE s.session_date = CURDATE()
            AND s.status = 'scheduled'
        ORDER BY s.start_time
        """
        result = self.execute_query(query)
        return result
    
    def update_session(self, session_id, session_date, start_time, end_time, location, max_capacity):
        """Update session details."""
        result = self.execute_procedure(
            'sp_update_session',
            (session_id, session_date, start_time, end_time, location, max_capacity)
        )
        return result
    
    def get_session_members(self, session_id):
        """Get all members booked for a session."""
        result = self.execute_procedure('sp_get_session_members', (session_id,))
        return result