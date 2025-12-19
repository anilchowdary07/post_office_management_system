from django.db import models
from django.contrib.auth.models import User
from services.models import Service
import uuid
import random
import string

def generate_tracking_number():
    return 'SP' + ''.join(random.choices(string.ascii_uppercase + string.digits, k=10))

class Shipment(models.Model):
    STATUS_CHOICES = (
        ('pending', 'Pending'),
        ('picked_up', 'Picked Up'),
        ('in_transit', 'In Transit'),
        ('out_for_delivery', 'Out for Delivery'),
        ('delivered', 'Delivered'),
        ('failed', 'Delivery Failed'),
        ('cancelled', 'Cancelled'),
    )

    tracking_number = models.CharField(max_length=20, unique=True, default=generate_tracking_number, editable=False)
    sender = models.ForeignKey(User, on_delete=models.CASCADE, related_name='sent_shipments', null=True, blank=True)
    service = models.ForeignKey(Service, on_delete=models.SET_NULL, null=True)
    
    sender_name = models.CharField(max_length=100, blank=True, help_text="Sender's name (optional, auto-filled from account)")
    sender_address = models.TextField(blank=True, help_text="Sender's address (optional)")
    sender_phone = models.CharField(max_length=20, blank=True, help_text="Sender's phone (optional)")
    
    recipient_name = models.CharField(max_length=100)
    recipient_address = models.TextField()
    recipient_phone = models.CharField(max_length=20)
    
    # Package Details
    product_name = models.TextField(help_text="List of items (e.g., 2 Books, 1 Laptop)", default="Package")
    quantity = models.PositiveIntegerField(default=1, help_text="Total number of items")
    weight = models.DecimalField(max_digits=5, decimal_places=2, help_text="Weight in kg")
    price = models.DecimalField(max_digits=10, decimal_places=2)
    
    current_status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    current_location = models.CharField(max_length=100, default='Origin Facility')
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    estimated_delivery = models.DateField(null=True, blank=True)

    def __str__(self):
        return f"{self.tracking_number} - {self.current_status}"

class TrackingEvent(models.Model):
    shipment = models.ForeignKey(Shipment, on_delete=models.CASCADE, related_name='events')
    location = models.CharField(max_length=100)
    description = models.TextField()
    status = models.CharField(max_length=20, choices=Shipment.STATUS_CHOICES)
    timestamp = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-timestamp']

    def __str__(self):
        return f"{self.shipment.tracking_number} - {self.status} at {self.location}"

