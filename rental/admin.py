from django.contrib import admin
from rental.models import Property, Room, Tenant, Payment, Document, SMSLog, Expense

@admin.register(Property)
class PropertyAdmin(admin.ModelAdmin):
    list_display = ('name', 'owner', 'address', 'total_rooms', 'created_at')
    search_fields = ('name', 'address', 'owner__username')
    list_filter = ('owner',)
    
@admin.register(Room)
class RoomAdmin(admin.ModelAdmin):
    list_display = ('property', 'room_number', 'rent_amount', 'is_occupied')
    list_filter = ('property', 'is_occupied')
    search_fields = ('room_number',)    
    
    
    
    
@admin.register(Tenant)
class TenantAdmin(admin.ModelAdmin):
    list_display = ('name', 'room', 'email', 'phone', 'lease_start', 'lease_end', 'created_at')
    list_filter = ('lease_start', 'lease_end')
    search_fields = ('name', 'room__room_number')  
    
@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ('tenant', 'amount', 'payment_method', 'rent_month', 'rent_year', 'status', 'payment_date')
    list_filter = ('payment_method', 'status', 'rent_month', 'rent_year')
    search_fields = ('tenant__name',)
    
    
@admin.register(Document)
class DocumentAdmin(admin.ModelAdmin):
    list_display = ('tenant', 'document_type', 'title', 'uploaded_at')
    list_filter = ('document_type', 'uploaded_at')
    search_fields = ('tenant__name', 'title')
    
    
@admin.register(SMSLog)
class SMSLogAdmin(admin.ModelAdmin):
    list_display = ('tenant', 'phone_number', 'status', 'sent_at')
    list_filter = ('status', 'sent_at')
    search_fields = ('tenant__name', 'phone_number')
    
    
@admin.register(Expense)
class ExpenseAdmin(admin.ModelAdmin):
    list_display = ('property', 'expense_type', 'description', 'amount', 'date_incurred')
    list_filter = ('expense_type', 'date_incurred', 'property')
    search_fields = ('property__name', 'description')      