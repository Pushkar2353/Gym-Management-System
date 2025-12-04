"""
Base Operations Class
Provides common database operations for all feature modules.
"""

from core.database import get_db_connection
import logging

logger = logging.getLogger(__name__)


class BaseOperations:
    """Base class for all operations classes."""
    
    def __init__(self):
        """Initialize base operations."""
        pass
    
    def execute_query(self, query, params=None, fetch=True, get_lastrowid=False):
        """
        Execute a database query.
        
        Args:
            query: SQL query string
            params: Query parameters (tuple or dict)
            fetch: Whether to fetch results (default: True)
            get_lastrowid: Whether to return last inserted ID (default: False)
            
        Returns:
            Query results (list of dicts), last row ID, or None
        """
        connection = None
        cursor = None
        
        try:
            connection = get_db_connection()
            if not connection:
                raise Exception("Failed to connect to database")
            
            cursor = connection.cursor(dictionary=True)
            cursor.execute(query, params or ())
            
            # If we need the last inserted ID
            if get_lastrowid:
                last_id = cursor.lastrowid
                connection.commit()
                return last_id
            
            # If this is an INSERT/UPDATE/DELETE without needing ID
            if not fetch:
                connection.commit()
                return None
            
            # If we need to fetch results (SELECT)
            results = cursor.fetchall()
            return results
            
        except Exception as e:
            if connection:
                connection.rollback()
            logger.error(f"Database query error: {str(e)}")
            raise Exception(f"Database error: {str(e)}")
            
        finally:
            if cursor:
                cursor.close()
            if connection:
                connection.close()
    
    def execute_procedure(self, procedure_name, params=None):
        """
        Execute a stored procedure.
        
        Args:
            procedure_name: Name of stored procedure
            params: Procedure parameters (tuple)
            
        Returns:
            Procedure results (list of dicts)
        """
        connection = None
        cursor = None
        
        try:
            connection = get_db_connection()
            if not connection:
                raise Exception("Failed to connect to database")
            
            cursor = connection.cursor(dictionary=True)
            cursor.callproc(procedure_name, params or ())
            
            # Fetch results from all result sets
            results = []
            for result in cursor.stored_results():
                results.extend(result.fetchall())
            
            connection.commit()
            return results
            
        except Exception as e:
            if connection:
                connection.rollback()
            logger.error(f"Procedure error: {str(e)}")
            raise Exception(f"Procedure error: {str(e)}")
            
        finally:
            if cursor:
                cursor.close()
            if connection:
                connection.close()
    
    def execute_with_connection(self, callback):
        """
        Execute a callback function with a database connection.
        Useful for complex operations that need manual connection management.
        
        Args:
            callback: Function that takes (connection, cursor) as arguments
            
        Returns:
            Result from callback function
        """
        connection = None
        cursor = None
        
        try:
            connection = get_db_connection()
            if not connection:
                raise Exception("Failed to connect to database")
            
            cursor = connection.cursor(dictionary=True)
            
            # Execute callback
            result = callback(connection, cursor)
            
            connection.commit()
            return result
            
        except Exception as e:
            if connection:
                connection.rollback()
            logger.error(f"Transaction error: {str(e)}")
            raise Exception(f"Transaction error: {str(e)}")
            
        finally:
            if cursor:
                cursor.close()
            if connection:
                connection.close()