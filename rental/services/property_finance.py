from django.db.models import Sum
from rental.models import Property, Payment

def rent_summary_per_property():
    result = []

    properties = Property.objects.all()

    for property in properties:
        payments = Payment.objects.filter(
            tenant__room__property=property
        )

        total_collected = payments.filter(
            status='paid'
        ).aggregate(total=Sum('amount'))['total'] or 0

        total_pending = payments.filter(
            status='pending'
        ).aggregate(total=Sum('amount'))['total'] or 0

        result.append({
            "property": property.name,
            "total_collected": total_collected,
            "total_pending": total_pending
        })

    return result
