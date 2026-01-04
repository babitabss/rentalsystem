# rentalsys/rental/services/sms_service.py

from datetime import datetime
from rental.models import SMSLog, Tenant

class SMSService:
    """
    Service class to handle SMS functionality.
    """

    def __init__(self):
        # Any config for SMS provider can go here
        pass

    def send_payment_confirmation(self, tenant, payment):
        """
        Send payment confirmation SMS to tenant
        """
        message = f"Dear {tenant.name}, your rent payment of Rs. {payment.amount} " \
                  f"for {payment.rent_month}/{payment.rent_year} has been received. Thank you!"
        return self._send_sms(tenant, message)

    def send_rent_reminder(self, tenant, amount, due_date=None):
        """
        Send rent reminder SMS to tenant
        """
        if due_date:
            message = f"Dear {tenant.name}, your rent of Rs. {amount} is due on {due_date}. " \
                      f"Please pay on time. Thank you!"
        else:
            message = f"Dear {tenant.name}, your rent of Rs. {amount} is pending. " \
                      f"Please pay at your earliest convenience. Thank you!"
        return self._send_sms(tenant, message)

    def send_bulk_sms(self, tenants, message_template):
        """
        Send bulk SMS to multiple tenants
        """
        results = []
        for tenant in tenants:
            message = message_template.format(
                tenant_name=tenant.name,
                rent_amount=tenant.room.rent_amount if getattr(tenant, "room", None) else 'N/A'
            )
            results.append(self._send_sms(tenant, message))
        return results

    def _send_sms(self, tenant, message):
        """
        Internal method to send SMS safely.
        Returns dict with status, sms_log_id, message/error.
        """
        if not tenant or not getattr(tenant, "id", None):
            return {
                'status': 'failed',
                'error': 'Invalid tenant object',
                'sms_log_id': None
            }

        # Determine phone number
        phone_number = getattr(tenant, "phone", None)
        if not phone_number:
            owner = getattr(getattr(tenant, "room", None), "property", None)
            owner = getattr(owner, "owner", None)
            phone_number = getattr(owner, "phone", None)

        if not phone_number:
            return {
                'status': 'failed',
                'error': 'No phone number available',
                'sms_log_id': None
            }

        sms_log = None
        try:
            # Create SMS log
            sms_log = SMSLog.objects.create(
                tenant=tenant,
                message=message,
                phone_number=phone_number,
                status='pending'
            )

            # Simulate sending SMS (replace with real API call later)
            sms_log.status = 'sent'
            sms_log.response = 'Message sent successfully'
            sms_log.save()

            return {
                'status': 'success',
                'sms_log_id': sms_log.id,
                'message': 'SMS sent successfully'
            }

        except Exception as e:
            return {
                'status': 'failed',
                'error': str(e),
                'sms_log_id': sms_log.id if sms_log else None
            }


# Global instance
sms_service = SMSService()
