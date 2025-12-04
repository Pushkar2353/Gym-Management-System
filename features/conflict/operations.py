"""
Conflict Resolution Operations
Handles automatic scheduling conflict detection and resolution.
"""

from core.database import get_db_connection
from datetime import datetime, date, time


class ConflictOperations:
    """Operations for conflict detection and resolution."""
    
    def __init__(self):
        """Initialize conflict operations."""
        pass
    
    def execute_query(self, query, params=None, fetch=True, fetch_one=False, get_lastrowid=False):
        """Execute database query with proper error handling."""
        try:
            connection = get_db_connection()
            cursor = connection.cursor(dictionary=True)
            
            if params:
                cursor.execute(query, params)
            else:
                cursor.execute(query)
            
            if get_lastrowid:
                last_id = cursor.lastrowid
                connection.commit()
                cursor.close()
                connection.close()
                return last_id
            
            if not fetch:
                connection.commit()
                affected_rows = cursor.rowcount
                cursor.close()
                connection.close()
                return affected_rows
            
            if fetch_one:
                result = cursor.fetchone()
            else:
                result = cursor.fetchall()
            
            cursor.close()
            connection.close()
            return result
        
        except Exception as e:
            print(f"Database error: {str(e)}")
            raise
    
    def detect_conflicts(self, session_id):
        """Detect scheduling conflicts for a session."""
        try:
            connection = get_db_connection()
            cursor = connection.cursor(dictionary=True)
            
            # Call stored procedure
            cursor.callproc('sp_detect_conflicts', [session_id])
            
            # Fetch results
            conflicts = []
            for result in cursor.stored_results():
                conflicts = result.fetchall()
            
            cursor.close()
            connection.close()
            
            return conflicts
        
        except Exception as e:
            print(f"Error detecting conflicts: {str(e)}")
            return []
    
    def find_alternative_trainers(self, trainer_id, session_date, start_time, end_time):
        """Find alternative trainers for a session."""
        try:
            connection = get_db_connection()
            cursor = connection.cursor(dictionary=True)
            
            # Call stored procedure
            cursor.callproc('sp_find_alternative_trainers', [trainer_id, session_date, start_time, end_time])
            
            # Fetch results
            alternatives = []
            for result in cursor.stored_results():
                alternatives = result.fetchall()
            
            cursor.close()
            connection.close()
            
            return alternatives
        
        except Exception as e:
            print(f"Error finding alternatives: {str(e)}")
            return []
    
    def calculate_member_priority(self, member_id):
        """Calculate priority score for a member."""
        try:
            connection = get_db_connection()
            cursor = connection.cursor(dictionary=True)
            
            # Call stored procedure
            cursor.callproc('sp_calculate_member_priority', [member_id])
            
            # Fetch results
            priority_data = None
            for result in cursor.stored_results():
                priority_data = result.fetchone()
            
            cursor.close()
            connection.close()
            
            return priority_data
        
        except Exception as e:
            print(f"Error calculating priority: {str(e)}")
            return None
    
    def log_conflict(self, conflict_type, session_id, trainer_id, member_id, resolution_details):
        """Log a conflict to the database."""
        try:
            connection = get_db_connection()
            cursor = connection.cursor(dictionary=True)
            
            # Call stored procedure
            cursor.callproc('sp_log_conflict', [conflict_type, session_id, trainer_id, member_id, resolution_details])
            
            # Fetch conflict_id
            conflict_id = None
            for result in cursor.stored_results():
                data = result.fetchone()
                if data:
                    conflict_id = data.get('conflict_id')
            
            connection.commit()
            cursor.close()
            connection.close()
            
            return conflict_id
        
        except Exception as e:
            print(f"Error logging conflict: {str(e)}")
            return None
    
    def get_demand_forecast(self):
        """Get demand forecast for session types."""
        try:
            connection = get_db_connection()
            cursor = connection.cursor(dictionary=True)
            
            # Call stored procedure
            cursor.callproc('sp_get_demand_forecast')
            
            # Fetch results
            forecast_data = []
            for result in cursor.stored_results():
                forecast_data = result.fetchall()
            
            cursor.close()
            connection.close()
            
            return forecast_data
        
        except Exception as e:
            print(f"Error getting demand forecast: {str(e)}")
            return []
    
    def check_session_capacity(self, session_id):
        """Check session capacity status."""
        try:
            connection = get_db_connection()
            cursor = connection.cursor(dictionary=True)
            
            # Call stored procedure
            cursor.callproc('sp_check_session_capacity', [session_id])
            
            # Fetch results
            capacity_data = None
            for result in cursor.stored_results():
                capacity_data = result.fetchone()
            
            cursor.close()
            connection.close()
            
            return capacity_data
        
        except Exception as e:
            print(f"Error checking capacity: {str(e)}")
            return None
    
    def get_all_conflicts(self, status=None):
        """Get all conflicts, optionally filtered by status."""
        query = """
        SELECT 
            cl.conflict_id,
            cl.conflict_type,
            cl.conflict_date,
            cl.resolution_status,
            cl.resolution_details,
            cl.resolved_date,
            s.session_type,
            s.session_date,
            s.start_time,
            CONCAT(t.first_name, ' ', t.last_name) AS trainer_name,
            CONCAT(m.first_name, ' ', m.last_name) AS member_name
        FROM conflict_log cl
        LEFT JOIN session s ON cl.session_id = s.session_id
        LEFT JOIN trainer t ON cl.trainer_id = t.trainer_id
        LEFT JOIN member m ON cl.member_id = m.member_id
        """
        
        if status:
            query += " WHERE cl.resolution_status = %s"
            params = (status,)
        else:
            params = None
        
        query += " ORDER BY cl.conflict_date DESC"
        
        return self.execute_query(query, params)
    
    def resolve_conflict(self, conflict_id, resolution_details):
        """Mark a conflict as resolved."""
        query = """
        UPDATE conflict_log
        SET resolution_status = 'resolved',
            resolution_details = %s,
            resolved_date = NOW()
        WHERE conflict_id = %s
        """
        return self.execute_query(query, (resolution_details, conflict_id), fetch=False)
    
    def get_trainer_availability(self, trainer_id):
        """Get trainer's availability schedule."""
        query = """
        SELECT 
            day_of_week,
            start_time,
            end_time,
            is_available
        FROM trainer_availability
        WHERE trainer_id = %s
        ORDER BY 
            FIELD(day_of_week, 'monday', 'tuesday', 'wednesday', 'thursday', 'friday', 'saturday', 'sunday')
        """
        return self.execute_query(query, (trainer_id,))