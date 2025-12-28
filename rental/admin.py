from django.contrib import admin
from .models import Property, Room, Tenant, Payment

# Register your models here.
@admin.register(Property)
class PropertyAdmin(admin.ModelAdmin):
    list_display = ('name', 'address', 'total_rooms', 'created_at')
    search_fields = ('name', 'address',)

@admin.register(Room)
class RoomAdmin(admin.ModelAdmin):
    list_display = ('property', 'room_number', 'rent_amount', 'is_occupied')
    list_filter = ('property', 'is_occupied')
    search_fields = ('room_number',)
    
@admin.register(Tenant)
class TenantAdmin(admin.ModelAdmin):
    list_display = ('name', 'phone', 'email', 'room', 'lease_start', 'lease_end', 'created_at')
    list_filter = ('lease_start', 'lease_end')
    search_fields = ('name', 'room__room_number')
    
@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ('tenant', 'amount', 'payment_method', 'rent_month', 'rent_year', 'status', 'payment_date')
    list_filter = ('payment_method', 'status', 'rent_month', 'rent_year')
    search_fields = ('tenant_name',)    
        

