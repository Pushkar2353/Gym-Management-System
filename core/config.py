"""
Configuration Module
Loads environment variables and application configuration.
"""

import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()


class Config:
    """Application configuration class."""
    
    # Database Configuration
    DB_HOST = os.getenv('DB_HOST', 'localhost')
    DB_PORT = int(os.getenv('DB_PORT', 3306))
    DB_USER = os.getenv('DB_USER', 'root')
    DB_PASSWORD = os.getenv('DB_PASSWORD', 'Admin@123')
    DB_NAME = os.getenv('DB_NAME', 'gym_management')
    
    # Application Configuration
    APP_SECRET_KEY = os.getenv('APP_SECRET_KEY', 'change-this-in-production')
    SESSION_TIMEOUT = int(os.getenv('SESSION_TIMEOUT', 1800))  # 30 minutes
    DEBUG_MODE = os.getenv('DEBUG_MODE', 'False').lower() == 'true'
    
    # Business Rules
    MAX_BOOKING_ADVANCE_DAYS = int(os.getenv('MAX_BOOKING_ADVANCE_DAYS', 30))
    MAX_SESSION_CAPACITY = int(os.getenv('MAX_SESSION_CAPACITY', 30))
    MIN_MEMBER_AGE = int(os.getenv('MIN_MEMBER_AGE', 18))
    
    # Membership Pricing (for display purposes)
    MEMBERSHIP_PRICES = {
        'basic': 29.00,
        'premium': 49.00,
        'vip': 99.00
    }
    
    @classmethod
    def get_db_config(cls):
        """Get database configuration as dictionary."""
        return {
            'host': cls.DB_HOST,
            'port': cls.DB_PORT,
            'user': cls.DB_USER,
            'password': cls.DB_PASSWORD,
            'database': cls.DB_NAME
        }


# Create global config instance
config = Config()