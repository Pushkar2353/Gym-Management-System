"""
Utility Functions
Common helper functions used across the application.
"""

import re
import hashlib
import secrets
from datetime import datetime, date
from typing import Tuple


# ==========================================
# VALIDATION FUNCTIONS
# ==========================================

def validate_email(email: str) -> Tuple[bool, str]:
    """Validate email format."""
    if not email:
        return (False, "Email is required")
    
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    
    if re.match(pattern, email):
        return (True, "Valid email")
    else:
        return (False, "Invalid email format")


def validate_phone(phone: str) -> Tuple[bool, str]:
    """Validate and clean phone number."""
    if not phone:
        return (False, "Phone is required")
    
    # Remove all non-digit characters
    clean = re.sub(r'[^\d]', '', str(phone))
    
    # Check if exactly 10 digits
    if len(clean) == 10:
        return (True, clean)
    
    return (False, f"Phone must be 10 digits (found {len(clean)})")


def validate_password_strength(password: str) -> Tuple[bool, str, int]:
    """Validate password strength and return score."""
    if not password:
        return (False, "Password is required", 0)
    
    score = 0
    messages = []
    
    # Length check
    if len(password) < 8:
        messages.append("At least 8 characters")
    else:
        score += 25
        if len(password) >= 12:
            score += 10
    
    # Uppercase check
    if not re.search(r'[A-Z]', password):
        messages.append("One uppercase letter")
    else:
        score += 20
    
    # Lowercase check
    if not re.search(r'[a-z]', password):
        messages.append("One lowercase letter")
    else:
        score += 20
    
    # Digit check
    if not re.search(r'\d', password):
        messages.append("One number")
    else:
        score += 15
    
    # Special character check
    if not re.search(r'[!@#$%^&*(),.?":{}|<>]', password):
        messages.append("One special character")
    else:
        score += 10
    
    if messages:
        return (False, "Password must contain: " + ", ".join(messages), score)
    
    return (True, "Strong password", score)


# ==========================================
# FORMATTING FUNCTIONS
# ==========================================

def format_phone(phone: str) -> str:
    """Format phone number for display."""
    if not phone:
        return "N/A"
    
    # Remove all non-digit characters
    clean = re.sub(r'[^\d]', '', str(phone))
    
    if len(clean) == 10:
        return f"{clean[:3]}-{clean[3:6]}-{clean[6:]}"
    
    return str(phone)


def format_date(date_value) -> str:
    """Format date for display."""
    if not date_value:
        return "N/A"
    
    # Handle string input
    if isinstance(date_value, str):
        try:
            date_value = datetime.strptime(date_value, "%Y-%m-%d").date()
        except:
            try:
                date_value = datetime.strptime(date_value, "%Y-%m-%d %H:%M:%S").date()
            except:
                return date_value
    
    # Handle datetime input
    if isinstance(date_value, datetime):
        date_value = date_value.date()
    
    # Format date object
    if isinstance(date_value, date):
        return date_value.strftime("%b %d, %Y")
    
    return str(date_value)


def format_currency(amount: float) -> str:
    """Format currency for display."""
    if amount is None:
        return "$0.00"
    
    try:
        return f"${float(amount):,.2f}"
    except (ValueError, TypeError):
        return "$0.00"


def format_time(time_value) -> str:
    """Format time for display."""
    if not time_value:
        return "N/A"
    
    # Handle string input
    if isinstance(time_value, str):
        try:
            time_parts = time_value.split(':')
            hour = int(time_parts[0])
            minute = int(time_parts[1])
            
            period = "AM" if hour < 12 else "PM"
            if hour == 0:
                hour = 12
            elif hour > 12:
                hour -= 12
            
            return f"{hour:02d}:{minute:02d} {period}"
        except:
            return time_value
    
    # Handle time object
    try:
        hour = time_value.hour
        minute = time_value.minute
        
        period = "AM" if hour < 12 else "PM"
        if hour == 0:
            hour = 12
        elif hour > 12:
            hour -= 12
        
        return f"{hour:02d}:{minute:02d} {period}"
    except:
        return str(time_value)


def format_duration(minutes: int) -> str:
    """Format duration in minutes to readable string."""
    if not minutes or minutes <= 0:
        return "0m"
    
    hours = minutes // 60
    mins = minutes % 60
    
    if hours > 0 and mins > 0:
        return f"{hours}h {mins}m"
    elif hours > 0:
        return f"{hours}h"
    else:
        return f"{mins}m"


def format_percentage(value: float, decimals: int = 1) -> str:
    """Format percentage for display."""
    if value is None:
        return "0%"
    
    try:
        return f"{float(value):.{decimals}f}%"
    except (ValueError, TypeError):
        return "0%"


# ==========================================
# SECURITY FUNCTIONS
# ==========================================

def hash_password(password: str) -> str:
    """Hash password using SHA-256."""
    if not password:
        return ""
    
    # Hash with SHA-256 (matches database expectations)
    return hashlib.sha256(password.encode('utf-8')).hexdigest()


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify a password against its hash."""
    if not plain_password or not hashed_password:
        return False
    
    return hash_password(plain_password) == hashed_password


def generate_token(length: int = 32) -> str:
    """Generate a secure random token."""
    return secrets.token_hex(length)


def sanitize_input(text: str) -> str:
    """Sanitize user input to prevent injection attacks."""
    if not text:
        return ""
    
    # Convert to string and strip whitespace
    text = str(text).strip()
    
    # Remove potentially dangerous characters
    dangerous_chars = ['<', '>', ';', '--', '/*', '*/']
    for char in dangerous_chars:
        text = text.replace(char, '')
    
    return text


# ==========================================
# UTILITY FUNCTIONS
# ==========================================

def calculate_age(birth_date) -> int:
    """Calculate age from birth date."""
    if not birth_date:
        return 0
    
    # Handle string input
    if isinstance(birth_date, str):
        try:
            birth_date = datetime.strptime(birth_date, "%Y-%m-%d").date()
        except:
            return 0
    
    # Handle datetime input
    if isinstance(birth_date, datetime):
        birth_date = birth_date.date()
    
    # Calculate age
    today = date.today()
    age = today.year - birth_date.year
    
    # Adjust if birthday hasn't occurred this year
    if today.month < birth_date.month or (today.month == birth_date.month and today.day < birth_date.day):
        age -= 1
    
    return age


def truncate_text(text: str, max_length: int = 50, suffix: str = "...") -> str:
    """Truncate text to specified length."""
    if not text:
        return ""
    
    text = str(text)
    
    if len(text) <= max_length:
        return text
    
    return text[:max_length - len(suffix)] + suffix


def clean_phone_number(phone: str) -> str:
    """Clean phone number to digits only."""
    if not phone:
        return ""
    
    # Remove all non-digit characters
    return re.sub(r'[^\d]', '', str(phone))


# ==========================================
# SAFE CONVERSION FUNCTIONS
# ==========================================

def safe_int(value, default=0):
    """Safely convert value to integer."""
    if value is None:
        return default
    
    try:
        return int(value)
    except (ValueError, TypeError):
        return default


def safe_float(value, default=0.0):
    """Safely convert value to float."""
    if value is None:
        return default
    
    try:
        return float(value)
    except (ValueError, TypeError):
        return default


def safe_str(value, default=""):
    """Safely convert value to string."""
    if value is None:
        return default
    
    return str(value)


def safe_bool(value, default=False):
    """Safely convert value to boolean."""
    if value is None:
        return default
    
    if isinstance(value, bool):
        return value
    
    if isinstance(value, str):
        return value.lower() in ('true', '1', 'yes', 'y', 't')
    
    try:
        return bool(value)
    except:
        return default