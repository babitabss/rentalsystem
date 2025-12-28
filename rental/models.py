from django.db import models
from django.forms import ValidationError

# Create your models here.
class Property(models.Model):   #property means house
    name = models.CharField(max_length=100, null= False, blank= False)
    address = models.CharField(max_length=200, null= False, blank=False)
    total_rooms = models.PositiveIntegerField(null= False, blank= False)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def clean(self):
        if self.total_rooms < 1:
            raise ValidationError("Total rooms must be at least 1.")
    
    def __str__(self):
        return self.name
    
class Room(models.Model):
    property = models.ForeignKey(Property, on_delete=models.CASCADE, related_name= 'rooms')  
    room_number = models.CharField(max_length=100, null= False, blank= False)  
    rent_amount = models.PositiveBigIntegerField(null= False, blank= False)
    is_occupied = models.BooleanField(default=False,)

        
    class Meta:
        unique_together = ('property', 'room_number')
          
        
    def __str__(self):
        return f"{self.property.name} - Room {self.room_number}"     
    
class Tenant(models.Model):
    name = models.CharField(max_length=100)
    email = models.EmailField(max_length=254, blank=True, null=True)
    phone = models.CharField(max_length=15, blank=True, null = True)
    room = models.OneToOneField('Room', on_delete= models.CASCADE, related_name='tenant')
    lease_start = models.DateField(blank=True, null=True)
    lease_end = models.DateField(blank=True, null =True)
    created_at = models.DateField(auto_now_add=True)
    
    def clean(self):
        if self.lease_start and self.lease_end:
            if self.lease_end < self.lease_start:
                raise ValidationError("Lease end date cannot be before lease start date.")
    
    def __str__(self):
        return self.name  
    
       
    
class Payment(models.Model):
    
    STATUS_CHOICES =(('paid','Paid'),('pending','Pending'))
    PAYMENT_METHODS = (('cash', 'Cash'),('online', 'Online'))
    
    tenant = models.ForeignKey('Tenant', on_delete=models.CASCADE, related_name = 'payments')
    amount = models.PositiveIntegerField(null = False, blank=False)
    payment_method = models.CharField(max_length=10, choices=PAYMENT_METHODS) 
    payment_date = models.DateField(auto_now_add=True)
    rent_month = models.PositiveSmallIntegerField()
    rent_year = models.PositiveSmallIntegerField()
    status = models.CharField(max_length=10, choices = STATUS_CHOICES, default= 'paid')    
    remarks = models.TextField(blank=True, null=True)
    
    class Meta:
        unique_together = ('tenant', 'rent_month', 'rent_year')
        
    def __str__(self):
        return f"{self.tenant.name} - {self.rent_month}/{self.rent_year}"    