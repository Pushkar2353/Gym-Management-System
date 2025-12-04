"""
Notification Operations
Business logic for notifications.
"""

from core.base import BaseOperations


class NotificationOperations(BaseOperations):
    """Operations for notification management."""
    
    def __init__(self):
        super().__init__()
    
    def get_user_notifications(self, user_id, unread_only=False):
        """Get notifications for a user."""
        return self.execute_procedure(
            'sp_get_user_notifications',
            (user_id, unread_only)
        )
    
    def mark_as_read(self, notification_id):
        """Mark a notification as read."""
        return self.execute_procedure('sp_mark_notification_read', (notification_id,))
    
    def get_unread_count(self, user_id):
        """Get count of unread notifications."""
        results = self.execute_procedure(
            'sp_get_unread_notification_count',
            (user_id,)
        )
        return results[0]['unread_count'] if results else 0
    
    def create_notification(self, user_id, title, message, notification_type='system'):
        """Create a new notification."""
        query = """
        INSERT INTO notification (user_id, title, message, notification_type, is_read, created_at)
        VALUES (%s, %s, %s, %s, FALSE, NOW())
        """
        
        return self.execute_query(
            query,
            (user_id, title, message, notification_type),
            fetch=False,
            get_lastrowid=True
        )