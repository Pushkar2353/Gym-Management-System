"""
Core Module
Core functionality for the gym management system.
"""

from .config import config, Config
from .database import get_db_connection, test_connection
from .base import BaseOperations
from .auth import (
    initialize_session,
    login,
    logout,
    is_authenticated,
    get_user_id,
    get_user_role,
    get_member_id,
    get_trainer_id,
    require_auth
)

__all__ = [
    'config',
    'Config',
    'get_db_connection',
    'test_connection',
    'BaseOperations',
    'initialize_session',
    'login',
    'logout',
    'is_authenticated',
    'get_user_id',
    'get_user_role',
    'get_member_id',
    'get_trainer_id',
    'require_auth'
]