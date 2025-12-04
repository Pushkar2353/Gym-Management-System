"""
Trainer Operations
Business logic for trainer management.
"""

from core.base import BaseOperations
from core.database import get_db_connection
from core.utils import hash_password, clean_phone_number


class TrainerOperations(BaseOperations):
    """Operations for trainer management."""
    
    def __init__(self):
        super().__init__()
    
    def create_trainer(self, email, password, first_name, last_name, phone,
                       qualification, specialization, salary=50000.0):
        """Create a new trainer account."""
        connection = None
        cursor = None
        
        try:
            # Clean phone
            clean_phone = clean_phone_number(phone)
            if len(clean_phone) != 10:
                raise ValueError(f"Phone must be 10 digits")
            
            # Hash password
            hashed_password = hash_password(password)
            
            # Get database connection
            connection = get_db_connection()
            if not connection:
                raise Exception("Failed to connect to database")
            
            cursor = connection.cursor(dictionary=True)
            
            # Create user account (role_id=2 for trainer)
            user_query = """
            INSERT INTO user (email, password_hash, role_id, created_at)
            VALUES (%s, %s, 2, NOW())
            """
            
            cursor.execute(user_query, (email, hashed_password))
            user_id = cursor.lastrowid
            
            if not user_id:
                raise Exception("Failed to create user account")
            
            # Create trainer record
            trainer_query = """
            INSERT INTO trainer (
                user_id, first_name, last_name, phone,
                qualification, specialization, salary,
                hire_date, status
            )
            VALUES (%s, %s, %s, %s, %s, %s, %s, CURDATE(), 'active')
            """
            
            cursor.execute(
                trainer_query,
                (user_id, first_name, last_name, clean_phone,
                 qualification, specialization, salary)
            )
            
            trainer_id = cursor.lastrowid
            
            if not trainer_id:
                raise Exception("Failed to create trainer record")
            
            # Commit transaction
            connection.commit()
            
            return {
                'trainer_id': trainer_id,
                'user_id': user_id
            }
            
        except ValueError as ve:
            if connection:
                connection.rollback()
            raise Exception(str(ve))
        except Exception as e:
            if connection:
                connection.rollback()
            raise Exception(f"Failed to create trainer: {str(e)}")
        finally:
            if cursor:
                cursor.close()
            if connection:
                connection.close()
    
    def get_trainer(self, trainer_id):
        """Get trainer by ID."""
        results = self.execute_procedure('sp_get_trainer_by_id', (trainer_id,))
        return results[0] if results else None
    
    def get_all_trainers(self, status=None):
        """Get all trainers."""
        return self.execute_procedure('sp_get_all_trainers', (status,))
    
    def get_trainer_clients(self, trainer_id):
        """Get clients for a trainer."""
        return self.execute_procedure('sp_get_trainer_clients', (trainer_id,))
    
    def get_trainer_stats(self, trainer_id):
        """Get trainer statistics."""
        results = self.execute_procedure('sp_get_trainer_stats', (trainer_id,))
        return results[0] if results else None