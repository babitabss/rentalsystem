from calendar import month_name
from rental.models import Payment

def overdue_tenants():
    result = []

    overdue_payments = Payment.objects.filter(status='pending').select_related(
        'tenant',
        'tenant__room',
        'tenant__room__property'
    )

    for payment in overdue_payments:
        result.append({
            "tenant": payment.tenant.name,
            "email": payment.tenant.email,
            "property": payment.tenant.room.property.name,
            "room": payment.tenant.room.room_number,
            "rent_month": month_name[payment.rent_month],
            "rent_year": payment.rent_year,
            "amount": payment.amount,
            "payment_method": payment.payment_method
        })

    return result
