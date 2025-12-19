from django.db import models
from django.contrib.auth.models import User

class AuditLog(models.Model):
    ACTION_CHOICES = (
        ('LOGIN', 'User Login'),
        ('LOGOUT', 'User Logout'),
        ('CREATE_SHIPMENT', 'Shipment Created'),
        ('UPDATE_SHIPMENT', 'Shipment Updated'),
        ('DELETE_SHIPMENT', 'Shipment Deleted'),
        ('PROFILE_UPDATE', 'Profile Updated'),
        ('OTHER', 'Other Action'),
    )

    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    action = models.CharField(max_length=20, choices=ACTION_CHOICES)
    details = models.TextField(help_text="Details of the action performed")
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    timestamp = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-timestamp']

    def __str__(self):
        return f"{self.user} - {self.action} - {self.timestamp}"

