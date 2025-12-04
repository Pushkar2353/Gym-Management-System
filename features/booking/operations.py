"""
Booking Operations
Business logic for session bookings with waitlist support.
"""

from core.base import BaseOperations
from core.database import get_db_connection
from features.notification.operations import NotificationOperations


class BookingOperations(BaseOperations):
    """Operations for booking management."""
    
    def __init__(self):
        super().__init__()
    
    def create_booking(self, session_id, member_id, notes=None):
        """Create a new booking with notifications."""
        try:
            result = self.execute_procedure('sp_create_booking', (session_id, member_id, notes))
            
            # Send notifications
            connection = get_db_connection()
            cursor = connection.cursor(dictionary=True)
            
            # Get session and member details
            cursor.execute("""
                SELECT 
                    s.session_type,
                    s.session_date,
                    s.start_time,
                    s.location,
                    CONCAT(t.first_name, ' ', t.last_name) as trainer_name,
                    s.trainer_id,
                    m.user_id as member_user_id,
                    t.user_id as trainer_user_id
                FROM session s
                JOIN trainer t ON s.trainer_id = t.trainer_id
                JOIN member m ON m.member_id = %s
                WHERE s.session_id = %s
            """, (member_id, session_id))
            
            details = cursor.fetchone()
            
            if details:
                notif_ops = NotificationOperations()
                
                # Notify member
                notif_ops.create_notification(
                    user_id=details['member_user_id'],
                    title='✅ Session Booked',
                    message=f'You successfully booked {details["session_type"].replace("_", " ").title()} on {details["session_date"]} at {details["start_time"]} with {details["trainer_name"]}.',
                    notification_type='booking'
                )
                
                # Notify trainer
                notif_ops.create_notification(
                    user_id=details['trainer_user_id'],
                    title='📅 New Booking',
                    message=f'A member has booked your {details["session_type"].replace("_", " ").title()} session on {details["session_date"]}.',
                    notification_type='booking'
                )
                
                # Notify admin
                notif_ops.create_notification(
                    user_id=1,
                    title='📅 New Session Booking',
                    message=f'Session booked: {details["session_type"].replace("_", " ").title()} on {details["session_date"]}.',
                    notification_type='booking'
                )
            
            cursor.close()
            connection.close()
            
            return result
        
        except Exception as e:
            raise Exception(f"Failed to create booking: {str(e)}")
    
    def get_member_bookings(self, member_id):
        """Get all bookings for a member."""
        return self.execute_procedure('sp_get_member_bookings', (member_id,))
    
    def get_upcoming_bookings(self, member_id):
        """Get upcoming bookings for a member."""
        return self.execute_procedure('sp_get_upcoming_bookings', (member_id,))
    
    def cancel_booking(self, booking_id, member_id):
        """Cancel a booking and notify next person on waitlist."""
        try:
            connection = get_db_connection()
            cursor = connection.cursor(dictionary=True)
            
            # Get booking details before canceling
            cursor.execute("""
                SELECT 
                    b.session_id,
                    s.session_type,
                    s.session_date,
                    s.start_time,
                    s.location,
                    CONCAT(t.first_name, ' ', t.last_name) as trainer_name,
                    m.user_id as member_user_id
                FROM booking b
                JOIN session s ON b.session_id = s.session_id
                JOIN trainer t ON s.trainer_id = t.trainer_id
                JOIN member m ON b.member_id = m.member_id
                WHERE b.booking_id = %s AND b.member_id = %s
            """, (booking_id, member_id))
            
            booking_info = cursor.fetchone()
            
            if not booking_info:
                cursor.close()
                connection.close()
                raise Exception("Booking not found")
            
            session_id = booking_info['session_id']
            
            cursor.close()
            connection.close()
            
            # Cancel the booking using stored procedure
            result = self.execute_procedure('sp_cancel_booking', (booking_id, member_id))
            
            # Notify member about cancellation
            notif_ops = NotificationOperations()
            notif_ops.create_notification(
                user_id=booking_info['member_user_id'],
                title='❌ Booking Cancelled',
                message=f'Your booking for {booking_info["session_type"].replace("_", " ").title()} on {booking_info["session_date"]} has been cancelled.',
                notification_type='booking'
            )
            
            # Check if someone is on waitlist
            self.notify_next_on_waitlist(session_id, booking_info)
            
            return result
        
        except Exception as e:
            raise Exception(f"Failed to cancel booking: {str(e)}")
    
    def notify_next_on_waitlist(self, session_id, session_info):
        """Notify next person on waitlist that a spot opened."""
        try:
            connection = get_db_connection()
            cursor = connection.cursor(dictionary=True)
            
            # Get next person on waitlist
            cursor.execute("""
                SELECT 
                    w.waitlist_id,
                    w.member_id,
                    w.position,
                    m.user_id,
                    CONCAT(m.first_name, ' ', m.last_name) as member_name
                FROM session_waitlist w
                JOIN member m ON w.member_id = m.member_id
                WHERE w.session_id = %s AND w.status = 'waiting'
                ORDER BY w.position ASC
                LIMIT 1
            """, (session_id,))
            
            next_person = cursor.fetchone()
            
            if next_person:
                # Mark as notified
                cursor.execute("""
                    UPDATE session_waitlist
                    SET status = 'notified', notified_date = NOW()
                    WHERE waitlist_id = %s
                """, (next_person['waitlist_id'],))
                
                connection.commit()
                
                # Send notification
                notif_ops = NotificationOperations()
                notif_ops.create_notification(
                    user_id=next_person['user_id'],
                    title='🎉 Spot Available!',
                    message=f'A spot opened for {session_info["session_type"].replace("_", " ").title()} on {session_info["session_date"]} at {session_info["start_time"]}. Book now before it fills up!',
                    notification_type='booking'
                )
                
                # Update positions for remaining waitlist members
                cursor.execute("""
                    UPDATE session_waitlist
                    SET position = position - 1
                    WHERE session_id = %s AND status = 'waiting' AND position > %s
                """, (session_id, next_person['position']))
                
                connection.commit()
            
            cursor.close()
            connection.close()
        
        except Exception as e:
            print(f"Error notifying waitlist: {str(e)}")
    
    def get_session_bookings(self, session_id):
        """Get all bookings for a session."""
        query = """
        SELECT 
            b.booking_id,
            CONCAT(m.first_name, ' ', m.last_name) AS member_name,
            b.status,
            b.attended,
            b.payment_status
        FROM booking b
        JOIN member m ON b.member_id = m.member_id
        WHERE b.session_id = %s
        ORDER BY b.booking_date
        """
        
        return self.execute_query(query, (session_id,))
    
    def join_waitlist(self, session_id, member_id):
        """Add member to session waitlist."""
        try:
            connection = get_db_connection()
            cursor = connection.cursor(dictionary=True)
            
            # Check if already on waitlist
            cursor.execute("""
                SELECT waitlist_id FROM session_waitlist
                WHERE session_id = %s AND member_id = %s AND status = 'waiting'
            """, (session_id, member_id))
            
            if cursor.fetchone():
                cursor.close()
                connection.close()
                raise Exception("You are already on the waitlist for this session")
            
            # Check if already booked
            cursor.execute("""
                SELECT booking_id FROM booking
                WHERE session_id = %s AND member_id = %s AND status = 'confirmed'
            """, (session_id, member_id))
            
            if cursor.fetchone():
                cursor.close()
                connection.close()
                raise Exception("You already have a confirmed booking for this session")
            
            # Get next position
            cursor.execute("""
                SELECT COALESCE(MAX(position), 0) + 1 as next_position
                FROM session_waitlist
                WHERE session_id = %s AND status = 'waiting'
            """, (session_id,))
            
            position = cursor.fetchone()['next_position']
            
            # Add to waitlist
            cursor.execute("""
                INSERT INTO session_waitlist (session_id, member_id, position, status)
                VALUES (%s, %s, %s, 'waiting')
            """, (session_id, member_id, position))
            
            connection.commit()
            cursor.close()
            connection.close()
            
            return position
        
        except Exception as e:
            raise Exception(f"Failed to join waitlist: {str(e)}")
    
    def get_waitlist_position(self, session_id, member_id):
        """Get member's position on waitlist."""
        try:
            connection = get_db_connection()
            cursor = connection.cursor(dictionary=True)
            
            cursor.execute("""
                SELECT position, join_date
                FROM session_waitlist
                WHERE session_id = %s AND member_id = %s AND status = 'waiting'
            """, (session_id, member_id))
            
            result = cursor.fetchone()
            
            cursor.close()
            connection.close()
            
            return result
        
        except Exception as e:
            return None
    
    def leave_waitlist(self, session_id, member_id):
        """Remove member from waitlist."""
        try:
            connection = get_db_connection()
            cursor = connection.cursor(dictionary=True)
            
            # Get position before removing
            cursor.execute("""
                SELECT position FROM session_waitlist
                WHERE session_id = %s AND member_id = %s
            """, (session_id, member_id))
            
            result = cursor.fetchone()
            
            if not result:
                cursor.close()
                connection.close()
                raise Exception("Not on waitlist")
            
            old_position = result['position']
            
            # Remove from waitlist
            cursor.execute("""
                DELETE FROM session_waitlist
                WHERE session_id = %s AND member_id = %s
            """, (session_id, member_id))
            
            # Update positions for members after this one
            cursor.execute("""
                UPDATE session_waitlist
                SET position = position - 1
                WHERE session_id = %s AND position > %s
            """, (session_id, old_position))
            
            connection.commit()
            cursor.close()
            connection.close()
            
            return True
        
        except Exception as e:
            raise Exception(f"Failed to leave waitlist: {str(e)}")
    
    def get_member_waitlists(self, member_id):
        """Get all sessions member is waitlisted for."""
        try:
            connection = get_db_connection()
            cursor = connection.cursor(dictionary=True)
            
            cursor.execute("""
                SELECT 
                    w.waitlist_id,
                    w.session_id,
                    w.position,
                    w.join_date,
                    s.session_type,
                    s.session_date,
                    s.start_time,
                    s.end_time,
                    s.location,
                    CONCAT(t.first_name, ' ', t.last_name) as trainer_name
                FROM session_waitlist w
                JOIN session s ON w.session_id = s.session_id
                JOIN trainer t ON s.trainer_id = t.trainer_id
                WHERE w.member_id = %s AND w.status = 'waiting'
                ORDER BY s.session_date, s.start_time
            """, (member_id,))
            
            waitlists = cursor.fetchall()
            
            cursor.close()
            connection.close()
            
            return waitlists
        
        except Exception as e:
            return []
    
    def check_and_book_from_waitlist(self, session_id):
        """Check if spot available and auto-book next waitlist member."""
        try:
            connection = get_db_connection()
            cursor = connection.cursor(dictionary=True)
            
            # Check if session has available spots
            cursor.execute("""
                SELECT 
                    s.max_capacity,
                    s.current_bookings,
                    (s.max_capacity - s.current_bookings) as available_spots
                FROM session s
                WHERE s.session_id = %s
            """, (session_id,))
            
            session = cursor.fetchone()
            
            if session and session['available_spots'] > 0:
                # Get next waitlist member
                cursor.execute("""
                    SELECT 
                        w.waitlist_id,
                        w.member_id,
                        m.user_id,
                        CONCAT(m.first_name, ' ', m.last_name) as member_name
                    FROM session_waitlist w
                    JOIN member m ON w.member_id = m.member_id
                    WHERE w.session_id = %s AND w.status = 'waiting'
                    ORDER BY w.position ASC
                    LIMIT 1
                """, (session_id,))
                
                next_member = cursor.fetchone()
                
                if next_member:
                    # Get session details for notification
                    cursor.execute("""
                        SELECT 
                            session_type,
                            session_date,
                            start_time,
                            location,
                            CONCAT(t.first_name, ' ', t.last_name) as trainer_name
                        FROM session s
                        JOIN trainer t ON s.trainer_id = t.trainer_id
                        WHERE s.session_id = %s
                    """, (session_id,))
                    
                    session_info = cursor.fetchone()
                    
                    # Mark as notified
                    cursor.execute("""
                        UPDATE session_waitlist
                        SET status = 'notified', notified_date = NOW()
                        WHERE waitlist_id = %s
                    """, (next_member['waitlist_id'],))
                    
                    connection.commit()
                    
                    # Send notification
                    notif_ops = NotificationOperations()
                    notif_ops.create_notification(
                        user_id=next_member['user_id'],
                        title='🎉 Spot Available!',
                        message=f'A spot opened for {session_info["session_type"].replace("_", " ").title()} on {session_info["session_date"]} at {session_info["start_time"]}. Book now!',
                        notification_type='booking'
                    )
            
            cursor.close()
            connection.close()
        
        except Exception as e:
            print(f"Error checking waitlist: {str(e)}")