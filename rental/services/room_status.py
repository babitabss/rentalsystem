from rental.models import Property, Room, Tenant
def vacant_rooms_per_property():
    result = []
    
    properties = Property.objects.all()
    
    for property in properties:
        total_rooms = Room.objects.filter(property=property).count()
        
        occupied_rooms = Tenant.objects.filter(room__property=property).values('room').distinct().count()
        vacant_rooms = total_rooms - occupied_rooms
        result.append({
            "property": property.name,
            "vacant_rooms": vacant_rooms
        })
    return result    