"""
Member Operations
Business logic for member management.
"""

from core.base import BaseOperations
from core.database import get_db_connection
from core.utils import hash_password, clean_phone_number


class MemberOperations(BaseOperations):
    """Operations for member management."""
    
    def __init__(self):
        super().__init__()
    
    def create_member(self, email, password, first_name, last_name, phone, 
                      date_of_birth, membership_type='basic',
                      emergency_contact_name=None, emergency_contact_phone=None):
        """Create a new member account."""
        connection = None
        cursor = None
        
        try:
            # Clean phone numbers
            clean_phone = clean_phone_number(phone)
            if len(clean_phone) != 10:
                raise ValueError(f"Phone must be 10 digits")
            
            clean_emergency_phone = None
            if emergency_contact_phone:
                clean_emergency_phone = clean_phone_number(emergency_contact_phone)
                if len(clean_emergency_phone) != 10:
                    raise ValueError(f"Emergency phone must be 10 digits")
            
            # Hash password
            hashed_password = hash_password(password)
            
            # Get database connection
            connection = get_db_connection()
            if not connection:
                raise Exception("Failed to connect to database")
            
            cursor = connection.cursor(dictionary=True)
            
            # Create user account (role_id=1 for customer)
            user_query = """
            INSERT INTO user (email, password_hash, role_id, created_at)
            VALUES (%s, %s, 1, NOW())
            """
            
            cursor.execute(user_query, (email, hashed_password))
            user_id = cursor.lastrowid
            
            if not user_id:
                raise Exception("Failed to create user account")
            
            # Create member record
            member_query = """
            INSERT INTO member (
                user_id, first_name, last_name, phone, date_of_birth,
                membership_type, emergency_contact_name, emergency_contact_phone,
                join_date, status
            )
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, CURDATE(), 'active')
            """
            
            cursor.execute(
                member_query,
                (user_id, first_name, last_name, clean_phone, date_of_birth,
                 membership_type, emergency_contact_name, clean_emergency_phone)
            )
            
            member_id = cursor.lastrowid
            
            if not member_id:
                raise Exception("Failed to create member record")
            
            # Commit transaction
            connection.commit()
            
            return {
                'member_id': member_id,
                'user_id': user_id,
                'email': email,
                'name': f"{first_name} {last_name}"
            }
            
        except ValueError as ve:
            if connection:
                connection.rollback()
            raise Exception(str(ve))
        except Exception as e:
            if connection:
                connection.rollback()
            raise Exception(f"Failed to create member: {str(e)}")
        finally:
            if cursor:
                cursor.close()
            if connection:
                connection.close()
    
    def get_member(self, member_id):
        """Get member by ID."""
        results = self.execute_procedure('sp_get_member_by_id', (member_id,))
        return results[0] if results else None
    
    def get_all_members(self, status=None):
        """Get all members with optional status filter."""
        return self.execute_procedure('sp_get_all_members', (status,))
    
    def search_members(self, search_term):
        """Search members by name, email, or phone."""
        return self.execute_procedure('sp_search_members', (search_term,))
    
    def update_member_profile(self, member_id, phone=None, emergency_contact_name=None, 
                               emergency_contact_phone=None):
        """Update member profile information."""
        # Clean phone numbers
        if phone:
            phone = clean_phone_number(phone)
        if emergency_contact_phone:
            emergency_contact_phone = clean_phone_number(emergency_contact_phone)
        
        return self.execute_procedure(
            'sp_update_member_profile',
            (member_id, phone, emergency_contact_name, emergency_contact_phone)
        )
    
    def update_member_status(self, member_id, status):
        """Update member status."""
        return self.execute_procedure('sp_update_member_status', (member_id, status))
    
    def check_email_exists(self, email):
        """Check if email already exists."""
        results = self.execute_procedure('sp_check_email_exists', (email,))
        return results[0]['email_exists'] == 1 if results else False