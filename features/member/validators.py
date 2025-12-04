"""
Member Validators
Validation rules for member data.
"""

from datetime import date
from core.utils import validate_email, validate_phone


class MemberValidators:
    """Validators for member operations."""
    
    @staticmethod
    def validate_registration(email, password, first_name, last_name, 
                              phone, date_of_birth, membership_type):
        """Validate member registration data."""
        errors = []
        
        # Email validation
        is_valid, message = validate_email(email)
        if not is_valid:
            errors.append(message)
        
        # Password validation
        if not password or len(password) < 8:
            errors.append("Password must be at least 8 characters")
        
        # Name validation
        if not first_name or len(first_name) < 2:
            errors.append("First name must be at least 2 characters")
        if not last_name or len(last_name) < 2:
            errors.append("Last name must be at least 2 characters")
        
        # Phone validation
        is_valid, message = validate_phone(phone)
        if not is_valid:
            errors.append(message)
        
        # Age validation
        if date_of_birth:
            age = (date.today() - date_of_birth).days // 365
            if age < 18:
                errors.append("Member must be at least 18 years old")
        
        # Membership type validation
        valid_types = ['basic', 'premium', 'vip']
        if membership_type not in valid_types:
            errors.append(f"Invalid membership type. Must be one of: {', '.join(valid_types)}")
        
        return errors
    
    @staticmethod
    def validate_profile_update(phone=None, emergency_contact_phone=None):
        """Validate profile update data."""
        errors = []
        
        if phone:
            is_valid, message = validate_phone(phone)
            if not is_valid:
                errors.append(message)
        
        if emergency_contact_phone:
            is_valid, message = validate_phone(emergency_contact_phone)
            if not is_valid:
                errors.append(f"Emergency {message}")
        
        return errors