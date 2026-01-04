from datetime import date, timedelta
from django.db.models import Q
from ..models import Tenant, Payment, Property
from .sms_service import sms_service


class PaymentReminderService:
    """
    Service class to handle automated payment reminders
    """
    
    @staticmethod
    def send_rent_reminders(days_before_due=3):
        """
        Send rent reminders to tenants before due date
        """
        # Get all tenants who don't have payments for the current month/year yet
        current_month = date.today().month
        current_year = date.today().year
        
        # Find tenants who don't have a payment record for this month yet
        tenants_without_payment = Tenant.objects.filter(
            room__is_occupied=True
        ).exclude(
            payments__rent_month=current_month,
            payments__rent_year=current_year
        )
        
        results = []
        for tenant in tenants_without_payment:
            # Calculate due date (e.g., 5th of the month)
            due_date = date(current_year, current_month, 5)  # Assuming rent is due on 5th
            
            # Check if we should send reminder (e.g., 3 days before due date)
            if date.today() >= due_date - timedelta(days=days_before_due):
                result = sms_service.send_rent_reminder(
                    tenant, 
                    tenant.room.rent_amount if tenant.room else 0,
                    due_date
                )
                results.append({
                    'tenant_id': tenant.id,
                    'tenant_name': tenant.name,
                    'result': result
                })
        
        return results
    
    @staticmethod
    def send_overdue_reminders():
        """
        Send reminders for overdue payments
        """
        # Get all pending payments that are past their due date
        overdue_payments = Payment.objects.filter(
            status__in=['pending', 'overdue'],
            due_date__lt=date.today()
        ).select_related('tenant')
        
        results = []
        for payment in overdue_payments:
            result = sms_service.send_rent_reminder(
                payment.tenant,
                payment.amount,
                payment.due_date
            )
            results.append({
                'payment_id': payment.id,
                'tenant_name': payment.tenant.name,
                'result': result
            })
        
        return results
    
    @staticmethod
    def create_monthly_payment_obligations():
        """
        Create payment obligations for all tenants for the current month
        This should be run at the beginning of each month
        """
        from datetime import date
        import calendar
        
        current_month = date.today().month
        current_year = date.today().year
        
        # Get all occupied rooms
        occupied_rooms = Tenant.objects.filter(
            room__is_occupied=True
        ).select_related('room')
        
        created_payments = []
        skipped_payments = []
        
        for tenant in occupied_rooms:
            # Check if payment already exists for this month/year
            existing_payment, created = Payment.objects.get_or_create(
                tenant=tenant,
                rent_month=current_month,
                rent_year=current_year,
                defaults={
                    'amount': tenant.room.rent_amount,
                    'status': 'pending',
                    'payment_method': 'cash',  # Default method until updated
                    'due_date': date(current_year, current_month, 
                                   calendar.monthrange(current_year, current_month)[1])  # Last day of month
                }
            )
            
            if created:
                created_payments.append(existing_payment)
            else:
                skipped_payments.append(existing_payment)
        
        return {
            'created': len(created_payments),
            'skipped': len(skipped_payments),
            'details': created_payments
        }


# Create a global instance
payment_reminder_service = PaymentReminderService()