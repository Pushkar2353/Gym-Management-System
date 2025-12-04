"""
Booking Validators
Validation rules for booking data.
"""


class BookingValidators:
    """Validators for booking operations."""
    
    @staticmethod
    def validate_booking(session_id, member_id):
        """Validate booking data."""
        errors = []
        
        if not session_id:
            errors.append("Session is required")
        
        if not member_id:
            errors.append("Member is required")
        
        return errors