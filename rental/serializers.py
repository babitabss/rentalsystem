from rest_framework import serializers
from rental.models import Property, Room, Tenant, Payment, Document, SMSLog, Expense
from datetime import date

class PropertySerializer(serializers.ModelSerializer):
    total_collected = serializers.SerializerMethodField()
    total_pending = serializers.SerializerMethodField()
    total_rooms = serializers.SerializerMethodField()
    occupied_rooms = serializers.SerializerMethodField()
    
    class Meta:
        model = Property
        fields = '__all__'
        read_only_fields = ('owner', 'created_at')
    
    def get_total_collected(self, obj):
        from django.db.models import Sum
        from django.db.models import Q
        from datetime import date
        current_month = date.today().month
        current_year = date.today().year
        total = obj.rooms.aggregate(
            total=Sum('tenant__payments__amount', 
                     filter=Q(tenant__payments__rent_month=current_month, 
                             tenant__payments__rent_year=current_year,
                             tenant__payments__status='paid'))
        )['total'] or 0
        return float(total)
    
    def get_total_pending(self, obj):
        from django.db.models import Sum
        from django.db.models import Q
        from datetime import date
        current_month = date.today().month
        current_year = date.today().year
        pending = obj.rooms.aggregate(
            total=Sum('tenant__payments__amount', 
                     filter=Q(tenant__payments__rent_month=current_month, 
                             tenant__payments__rent_year=current_year,
                             tenant__payments__status='pending'))
        )['total'] or 0
        return float(pending)
    
    def get_total_rooms(self, obj):
        return obj.rooms.count()
    
    def get_occupied_rooms(self, obj):
        return obj.rooms.filter(is_occupied=True).count()


class TenantSerializer(serializers.ModelSerializer):
    room_details = serializers.SerializerMethodField()
    property_details = serializers.SerializerMethodField()

    class Meta:
        model = Tenant
        fields = '__all__'
        read_only_fields = ('created_at',)

    def get_room_details(self, obj):
        room = obj.room
        if not room:
            return None
        return {
            "id": room.id,
            "room_number": room.room_number,
            "rent_amount": float(room.rent_amount),
            "is_occupied": room.is_occupied,
        }

    def get_property_details(self, obj):
        if not obj.room or not obj.room.property:
            return None
        prop = obj.room.property
        return {
            "id": prop.id,
            "name": prop.name,
            "address": prop.address,
        }

    def to_representation(self, instance):
        data = super().to_representation(instance)

        current_month = date.today().month
        current_year = date.today().year

        try:
            payment = instance.payments.get(
                rent_month=current_month,
                rent_year=current_year
            )
            data['current_month_payment_status'] = payment.status
            data['current_month_payment_amount'] = float(payment.amount)
        except instance.payments.model.DoesNotExist:
            data['current_month_payment_status'] = 'pending'
            data['current_month_payment_amount'] = float(
                instance.room.rent_amount if instance.room else 0
            )

        return data
    
    
class RoomSerializer(serializers.ModelSerializer):
    tenant_details = serializers.SerializerMethodField()

    class Meta:
        model = Room
        fields = '__all__'

    def get_tenant_details(self, obj):
        tenant = getattr(obj, 'tenant', None)
        if not tenant:
            return None

        return {
            "id": tenant.id,
            "name": tenant.name,
            "phone": tenant.phone,
        }

    def to_representation(self, instance):
        data = super().to_representation(instance)

        if instance.is_occupied and hasattr(instance, 'tenant'):
            tenant = instance.tenant
            current_month = date.today().month
            current_year = date.today().year

            try:
                payment = tenant.payments.get(
                    rent_month=current_month,
                    rent_year=current_year
                )
                data['tenant_payment_status'] = payment.status
            except tenant.payments.model.DoesNotExist:
                data['tenant_payment_status'] = 'pending'

        return data    



class PaymentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Payment
        fields = '__all__'
        read_only_fields = ('created_at', 'updated_at')


class DocumentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Document
        fields = '__all__'
        read_only_fields = ('uploaded_at',)


class SMSLogSerializer(serializers.ModelSerializer):
    class Meta:
        model = SMSLog
        fields = '__all__'
        read_only_fields = ('sent_at',)


class ExpenseSerializer(serializers.ModelSerializer):
    class Meta:
        model = Expense
        fields = '__all__'
        read_only_fields = ('created_at',)
