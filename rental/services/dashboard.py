
from calendar import month_name
from rental.models import Tenant, Payment

def monthly_summary():
    tenants = Tenant.objects.select_related('room', 'room__property').all()
    dashboard = []
    
    
    for tenant in tenants:
        tenant_total_collected = 0
        tenant_total_pending = 0
        
        payments = tenant.payments.all().order_by('rent_year', 'rent_month')
        
        for payment in payments:
            if payment.status == 'paid':
                tenant_total_collected += payment.amount
            else:
                tenant_total_pending += payment.amount  
                
            dashboard.append({
                "tenant": tenant.name,
                "property": tenant.room.property.name,
                "month": month_name[payment.rent_month],
                "year": payment.rent_year,
                "amount": payment.amount,
                "status": payment.status,
                "payment_method": payment.payment_method,
                "payment_date": payment.payment_date
                
            })    
        dashboard.append({
            "tenant": tenant.name,
            "property": tenant.room.property.name,
            "summary_total_collected": tenant_total_collected,
            "summary_total_pending": tenant_total_pending
        }) 
    return dashboard         
    