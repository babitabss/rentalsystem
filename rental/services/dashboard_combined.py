from rental.services.dashboard import monthly_summary
from rental.services.overdue import overdue_tenants
from rental.services.room_status import vacant_rooms_per_property
from rental.services.property_finance import rent_summary_per_property

def dashboard_data():
    return {
        "monthly_summary": monthly_summary(),
        "vacant_rooms": vacant_rooms_per_property(),
        "overdue_tenants": overdue_tenants(),
        "property_finance": rent_summary_per_property(),
    }

