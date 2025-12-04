"""
Payment Operations
Business logic for payment processing.
"""

from core.base import BaseOperations


class PaymentOperations(BaseOperations):
    """Operations for payment management."""
    
    def __init__(self):
        super().__init__()
    
    def record_payment(self, member_id, amount, payment_method, 
                       payment_type='membership', description=None, 
                       transaction_ref=None):
        """Record a new payment."""
        return self.execute_procedure(
            'sp_record_payment',
            (member_id, amount, payment_method, payment_type, 
             description, transaction_ref)
        )
    
    def get_payment_history(self, member_id):
        """Get payment history for a member."""
        return self.execute_procedure('sp_get_payment_history', (member_id,))
    
    def get_payment_summary(self, member_id):
        """Get payment summary for a member."""
        results = self.execute_procedure('sp_get_payment_summary', (member_id,))
        return results[0] if results else None
    
    def get_all_payments(self, limit=100):
        """Get recent payments."""
        query = """
        SELECT * FROM v_payment_history
        ORDER BY payment_date DESC
        LIMIT %s
        """
        
        return self.execute_query(query, (limit,))