from django.db.models import Sum, Count, Q
from django.utils import timezone
from datetime import date, datetime
from ..models import Property, Tenant, Payment, Expense


class FinancialService:
    """
    Service class to handle financial calculations and reporting
    """
    
    @staticmethod
    def get_property_financial_summary(property_id, year=None, month=None):
        """
        Get financial summary for a property
        """
        if year is None:
            year = date.today().year
        if month is None:
            month = date.today().month
            
        property_obj = Property.objects.get(id=property_id)
        
        # Calculate collected amount
        collected = property_obj.rooms.aggregate(
            total=Sum('tenant__payments__amount',
                     filter=Q(tenant__payments__rent_month=month,
                             tenant__payments__rent_year=year,
                             tenant__payments__status='paid')
                     )
        )['total'] or 0
        
        # Calculate pending amount
        pending = property_obj.rooms.aggregate(
            total=Sum('tenant__payments__amount',
                     filter=Q(tenant__payments__rent_month=month,
                             tenant__payments__rent_year=year,
                             tenant__payments__status='pending')
                     )
        )['total'] or 0
        
        # Calculate total expected (sum of all room rents for this property)
        total_expected = property_obj.rooms.aggregate(
            total=Sum('rent_amount')
        )['total'] or 0
        
        # Calculate expenses for the property in the given month/year
        expenses = property_obj.expenses.filter(
            date_incurred__year=year,
            date_incurred__month=month
        ).aggregate(total=Sum('amount'))['total'] or 0
        
        return {
            'property_name': property_obj.name,
            'collected': float(collected),
            'pending': float(pending),
            'total_expected': float(total_expected),
            'expenses': float(expenses),
            'net_income': float(collected - expenses),
            'collection_rate': (float(collected) / float(total_expected) * 100) if total_expected > 0 else 0
        }
    
    @staticmethod
    def get_all_properties_summary(year=None, month=None):
        """
        Get financial summary for all properties of the current user
        """
        if year is None:
            year = date.today().year
        if month is None:
            month = date.today().month
            
        properties = Property.objects.all()  # In actual implementation, filter by owner=request.user
        summaries = []
        
        for prop in properties:
            summary = FinancialService.get_property_financial_summary(prop.id, year, month)
            summaries.append(summary)
        
        # Calculate overall totals
        total_collected = sum(s['collected'] for s in summaries)
        total_pending = sum(s['pending'] for s in summaries)
        total_expected = sum(s['total_expected'] for s in summaries)
        total_expenses = sum(s['expenses'] for s in summaries)
        net_income = total_collected - total_expenses
        
        return {
            'properties': summaries,
            'total_collected': total_collected,
            'total_pending': total_pending,
            'total_expected': total_expected,
            'total_expenses': total_expenses,
            'net_income': net_income,
            'overall_collection_rate': (total_collected / total_expected * 100) if total_expected > 0 else 0
        }
    
    @staticmethod
    def get_tenant_payment_status(property_id, year=None, month=None):
        """
        Get payment status for all tenants in a property
        """
        if year is None:
            year = date.today().year
        if month is None:
            month = date.today().month
            
        tenants = Tenant.objects.filter(room__property_id=property_id)
        tenant_statuses = []
        
        for tenant in tenants:
            try:
                payment = tenant.payments.get(rent_month=month, rent_year=year)
                status = payment.status
                amount = float(payment.amount)
            except Payment.DoesNotExist:
                status = 'pending'
                amount = float(tenant.room.rent_amount) if tenant.room else 0.0
                
            tenant_statuses.append({
                'tenant_id': tenant.id,
                'tenant_name': tenant.name,
                'room_number': tenant.room.room_number if tenant.room else 'N/A',
                'phone': tenant.phone,
                'email': tenant.email,
                'payment_status': status,
                'amount': amount,
                'payment_date': getattr(payment, 'payment_date', None) if 'payment' in locals() else None
            })
        
        return tenant_statuses
    
    @staticmethod
    def get_monthly_trend(property_id, year=None):
        """
        Get monthly collection trend for a property
        """
        if year is None:
            year = date.today().year
            
        monthly_data = []
        for month in range(1, 13):
            collected = 0
            pending = 0
            
            try:
                collected = Payment.objects.filter(
                    tenant__room__property_id=property_id,
                    rent_month=month,
                    rent_year=year,
                    status='paid'
                ).aggregate(total=Sum('amount'))['total'] or 0
                
                pending = Payment.objects.filter(
                    tenant__room__property_id=property_id,
                    rent_month=month,
                    rent_year=year,
                    status='pending'
                ).aggregate(total=Sum('amount'))['total'] or 0
            except:
                pass
            
            monthly_data.append({
                'month': month,
                'collected': float(collected),
                'pending': float(pending),
                'total': float(collected + pending)
            })
        
        return monthly_data
    
    @staticmethod
    def get_overdue_payments(property_id, days_past_due=0):
        """
        Get overdue payments for a property
        """
        from datetime import timedelta
        cutoff_date = date.today() - timedelta(days=days_past_due)
        
        overdue_payments = Payment.objects.filter(
            tenant__room__property_id=property_id,
            status__in=['pending', 'overdue'],
            due_date__lt=cutoff_date if days_past_due > 0 else date.today()
        ).select_related('tenant__room')
        
        overdue_list = []
        for payment in overdue_payments:
            overdue_list.append({
                'tenant_name': payment.tenant.name,
                'room_number': payment.tenant.room.room_number,
                'amount': float(payment.amount),
                'due_date': payment.due_date,
                'rent_month': payment.rent_month,
                'rent_year': payment.rent_year,
                'days_overdue': (date.today() - payment.due_date).days if payment.due_date else 0
            })
        
        return overdue_list


# Create a global instance
financial_service = FinancialService()