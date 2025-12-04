"""
Database Connection Module
Handles MySQL database connections.
"""

import mysql.connector
from mysql.connector import Error
import logging
from core.config import config

logger = logging.getLogger(__name__)


def get_db_connection():
    """
    Create and return a database connection.
    
    Returns:
        MySQL connection object or None if connection fails
    """
    try:
        connection = mysql.connector.connect(
            host=config.DB_HOST,
            port=config.DB_PORT,
            user=config.DB_USER,
            password=config.DB_PASSWORD,
            database=config.DB_NAME,
            autocommit=False  # Manual commit for transactions
        )
        
        if connection.is_connected():
            return connection
        else:
            logger.error("Failed to connect to database")
            return None
            
    except Error as e:
        logger.error(f"Database connection error: {e}")
        return None


def test_connection():
    """
    Test database connection.
    
    Returns:
        Tuple of (success: bool, message: str)
    """
    try:
        connection = get_db_connection()
        
        if not connection:
            return (False, "Could not establish database connection")
        
        cursor = connection.cursor()
        cursor.execute("SELECT 1")
        result = cursor.fetchone()
        
        cursor.close()
        connection.close()
        
        if result:
            return (True, "Database connection successful")
        else:
            return (False, "Database connection test failed")
            
    except Error as e:
        return (False, f"Connection test error: {str(e)}")


def close_connection(connection, cursor=None):
    """
    Safely close database connection and cursor.
    
    Args:
        connection: MySQL connection object
        cursor: MySQL cursor object (optional)
    """
    try:
        if cursor:
            cursor.close()
        if connection and connection.is_connected():
            connection.close()
    except Error as e:
        logger.error(f"Error closing connection: {e}")