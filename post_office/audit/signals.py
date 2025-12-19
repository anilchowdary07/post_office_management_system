from django.contrib.auth.signals import user_logged_in, user_logged_out
from django.db.models.signals import post_save, post_delete
from django.dispatch import receiver
from django.contrib.auth.models import User
from tracking.models import Shipment
from .models import AuditLog

def get_client_ip(request):
    x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
    if x_forwarded_for:
        ip = x_forwarded_for.split(',')[0]
    else:
        ip = request.META.get('REMOTE_ADDR')
    return ip

@receiver(user_logged_in)
def log_user_login(sender, request, user, **kwargs):
    AuditLog.objects.create(
        user=user,
        action='LOGIN',
        details=f"User {user.username} logged in.",
        ip_address=get_client_ip(request)
    )

@receiver(user_logged_out)
def log_user_logout(sender, request, user, **kwargs):
    if user:
        AuditLog.objects.create(
            user=user,
            action='LOGOUT',
            details=f"User {user.username} logged out.",
            ip_address=get_client_ip(request)
        )

@receiver(post_save, sender=Shipment)
def log_shipment_save(sender, instance, created, **kwargs):
    if created:
        action = 'CREATE_SHIPMENT'
        details = f"Shipment {instance.tracking_number} created for {instance.recipient_name}."
    else:
        action = 'UPDATE_SHIPMENT'
        details = f"Shipment {instance.tracking_number} updated. Status: {instance.current_status}."
    
    # Note: We don't have access to the request/user here easily in a signal
    # unless we use thread locals or pass it explicitly.
    # For now, we'll log the sender as the user if available.
    
    AuditLog.objects.create(
        user=instance.sender,
        action=action,
        details=details
    )
