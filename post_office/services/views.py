from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from django.db.models import Q
from .models import Service
from tracking.models import Shipment, TrackingEvent

# Create your views here.

def home(request):
    """
    Home page view for the post office management system
    """
    services = Service.objects.filter(is_active=True)[:6]
    context = {
        'title': 'Welcome to Post Office Management System',
        'services': services,
        'services_count': Service.objects.filter(is_active=True).count(),
        'tracking_count': 0,
    }
    return render(request, 'home.html', context)

def services_list(request):
    services = Service.objects.filter(is_active=True)
    return render(request, 'services/services_list.html', {'services': services})

def service_detail(request, slug):
    service = get_object_or_404(Service, slug=slug)
    return render(request, 'services/service_detail.html', {'service': service})

def price_calculator(request):
    services = Service.objects.filter(is_active=True)
    context = {
        'services': services
    }
    if request.method == 'POST':
        try:
            service_id = request.POST.get('service')
            weight = float(request.POST.get('weight', 0))
            destination = request.POST.get('destination', 'national')
            
            service = Service.objects.get(id=service_id)
            
            # Pricing Logic
            base_price = float(service.base_price)
            weight_cost = weight * 10  # ₹10 per kg
            
            # Destination Multiplier
            multipliers = {
                'local': 1.0,
                'national': 1.5,
                'international': 5.0
            }
            multiplier = multipliers.get(destination, 1.5)
            
            subtotal = base_price + weight_cost
            total_price = subtotal * multiplier
            
            context['result'] = {
                'service': service.name,
                'weight': weight,
                'destination': destination.title(),
                'base_price': base_price,
                'weight_cost': weight_cost,
                'multiplier': multiplier,
                'price': total_price
            }
        except (Service.DoesNotExist, ValueError):
            context['error'] = "Invalid input. Please check your details."
            
    return render(request, 'services/price_calculator.html', context)

def contact(request):
    if request.method == 'POST':
        # Handle contact form submission (placeholder)
        pass
    return render(request, 'services/contact.html')

@login_required
def staff_dashboard(request):
    if not (request.user.is_staff or request.user.is_superuser):
        messages.error(request, "You don't have permission to access the staff dashboard. Only staff members can access this page.")
        return redirect('services:home')
    
    shipments = Shipment.objects.all().order_by('-created_at')
    
    search_query = request.GET.get('search', '')
    status_filter = request.GET.get('status', '')
    
    if search_query:
        shipments = shipments.filter(
            Q(tracking_number__icontains=search_query) |
            Q(sender__username__icontains=search_query) |
            Q(sender__email__icontains=search_query) |
            Q(recipient_name__icontains=search_query) |
            Q(recipient_phone__icontains=search_query)
        )
    
    if status_filter:
        shipments = shipments.filter(current_status=status_filter)
    
    shipments_count = Shipment.objects.count()
    pending_count = Shipment.objects.filter(current_status='pending').count()
    delivered_count = Shipment.objects.filter(current_status='delivered').count()
    in_transit_count = Shipment.objects.filter(current_status__in=['in_transit', 'out_for_delivery', 'picked_up']).count()
    
    total_revenue = sum(shipment.price for shipment in Shipment.objects.all())
    
    status_choices = Shipment.STATUS_CHOICES
    
    context = {
        'shipments': shipments,
        'shipments_count': shipments_count,
        'pending_count': pending_count,
        'delivered_count': delivered_count,
        'in_transit_count': in_transit_count,
        'total_revenue': total_revenue,
        'search_query': search_query,
        'status_filter': status_filter,
        'status_choices': status_choices,
    }
    
    return render(request, 'staff_dashboard.html', context)

@login_required
@require_POST
def update_shipment_status(request, tracking_number):
    if not (request.user.is_staff or request.user.is_superuser):
        messages.error(request, "You don't have permission to update shipments.")
        return redirect('services:home')
    shipment = get_object_or_404(Shipment, tracking_number=tracking_number)
    new_status = request.POST.get('status')
    
    if new_status not in dict(Shipment.STATUS_CHOICES):
        return JsonResponse({'success': False, 'error': 'Invalid status'}, status=400)
    
    shipment.current_status = new_status
    shipment.save()
    
    TrackingEvent.objects.create(
        shipment=shipment,
        location=shipment.current_location,
        description=f'Status updated to {shipment.get_current_status_display()} by staff',
        status=new_status
    )
    
    messages.success(request, f"Shipment {tracking_number} status updated to {shipment.get_current_status_display()}")
    
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return JsonResponse({
            'success': True,
            'status': new_status,
            'status_display': shipment.get_current_status_display()
        })
    
    return redirect('services:staff_dashboard')
