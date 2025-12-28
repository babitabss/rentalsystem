from rental.services.overdue import overdue_tenants
from rental.services.notifications import send_email

def send_overdue_notifications():
    overdue_list = overdue_tenants()  # Get tenants with pending rent
    for tenant_info in overdue_list:
        tenant_name = tenant_info['tenant']
        tenant_email = tenant_info['email']  # Tenant's email must exist
        month = tenant_info['rent_month']
        year = tenant_info['rent_year']
        amount = tenant_info['amount']

        subject = f"Rent Reminder: {month}/{year}"
        message = f"Dear {tenant_name},\n\n" \
                  f"You have pending rent of {amount} for {month}/{year}.\n" \
                  f"Please pay as soon as possible.\n\nThank you."
        
        send_email(tenant_email, subject, message)