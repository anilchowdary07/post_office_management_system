from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import HttpResponse, JsonResponse
from django.views.decorators.http import require_http_methods
from .models import Shipment, TrackingEvent
from .forms import ShipmentForm, EditShipmentForm
from services.models import Service
import datetime
import qrcode
from io import BytesIO
import base64

def track_package(request):
    if request.method == 'GET' and 'tracking_number' in request.GET:
        tracking_number = request.GET.get('tracking_number')
        if tracking_number:
            return redirect('tracking:tracking_result', tracking_number=tracking_number)
    return render(request, 'tracking/track_package.html')

def tracking_result(request, tracking_number):
    try:
        shipment = Shipment.objects.get(tracking_number=tracking_number)
        events = shipment.events.all().order_by('-timestamp')
        
        status_progress = {
            'pending': 5,
            'picked_up': 25,
            'in_transit': 50,
            'out_for_delivery': 80,
            'delivered': 100,
            'failed': 100,
            'cancelled': 100
        }
        progress = status_progress.get(shipment.current_status, 0)
        
        can_edit = shipment.current_status == 'pending' and (request.user.is_authenticated and shipment.sender == request.user or request.user.is_staff)
        can_cancel = shipment.current_status == 'pending' and (request.user.is_authenticated and shipment.sender == request.user or request.user.is_staff)
        
        return render(request, 'tracking/tracking_result.html', {
            'shipment': shipment,
            'events': events,
            'progress': progress,
            'can_edit': can_edit,
            'can_cancel': can_cancel
        })
    except Shipment.DoesNotExist:
        messages.error(request, f"Tracking number {tracking_number} not found.")
        return redirect('tracking:track_package')

@login_required
def shipping_history(request):
    shipments = Shipment.objects.filter(sender=request.user).order_by('-created_at')
    return render(request, 'tracking/shipping_history.html', {'shipments': shipments})

@login_required
def create_shipment(request):
    if request.user.is_staff or request.user.is_superuser:
        messages.info(request, "Staff members should use the Counter Booking system to process customer shipments.")
        return redirect('tracking:staff_counter_booking')
    
    if request.method == 'POST':
        form = ShipmentForm(request.POST)
        if form.is_valid():
            shipment = form.save(commit=False)
            shipment.sender = request.user
            
            base_price = shipment.service.base_price
            weight_cost = shipment.weight * 10
            shipment.price = float(base_price) + float(weight_cost)
            
            shipment.estimated_delivery = datetime.date.today() + datetime.timedelta(days=3)
            
            shipment.save()
            
            TrackingEvent.objects.create(
                shipment=shipment,
                location='Origin Facility',
                description='Shipment created and ready for processing',
                status='pending'
            )
            
            messages.success(request, f"✓ Shipment created! Tracking Number: {shipment.tracking_number}")
            return redirect('tracking:tracking_result', tracking_number=shipment.tracking_number)
    else:
        form = ShipmentForm()
    
    return render(request, 'tracking/create_shipment.html', {'form': form})

@login_required
def edit_shipment(request, tracking_number):
    shipment = get_object_or_404(Shipment, tracking_number=tracking_number)
    
    if shipment.sender != request.user and not request.user.is_staff:
        messages.error(request, "You don't have permission to edit this shipment.")
        return redirect('tracking:tracking_result', tracking_number=tracking_number)
    
    if shipment.current_status != 'pending':
        messages.error(request, "Only pending shipments can be edited.")
        return redirect('tracking:tracking_result', tracking_number=tracking_number)
    
    if request.method == 'POST':
        form = EditShipmentForm(request.POST, instance=shipment)
        if form.is_valid():
            shipment = form.save(commit=False)
            
            base_price = shipment.service.base_price
            weight_cost = shipment.weight * 10
            shipment.price = float(base_price) + float(weight_cost)
            
            shipment.save()
            
            TrackingEvent.objects.create(
                shipment=shipment,
                location='Origin Facility',
                description='Shipment details updated',
                status='pending'
            )
            
            messages.success(request, "Shipment updated successfully!")
            return redirect('tracking:tracking_result', tracking_number=tracking_number)
    else:
        form = EditShipmentForm(instance=shipment)
    
    return render(request, 'tracking/edit_shipment.html', {'form': form, 'shipment': shipment})

@login_required
def cancel_shipment(request, tracking_number):
    shipment = get_object_or_404(Shipment, tracking_number=tracking_number)
    
    if shipment.sender != request.user and not request.user.is_staff:
        messages.error(request, "You don't have permission to cancel this shipment.")
        return redirect('tracking:tracking_result', tracking_number=tracking_number)
    
    if shipment.current_status != 'pending':
        messages.error(request, "Only pending shipments can be cancelled.")
        return redirect('tracking:tracking_result', tracking_number=tracking_number)
    
    if request.method == 'POST':
        shipment.current_status = 'cancelled'
        shipment.save()
        
        TrackingEvent.objects.create(
            shipment=shipment,
            location='Origin Facility',
            description='Shipment cancelled by user',
            status='cancelled'
        )
        
        messages.success(request, "Shipment cancelled successfully!")
        return redirect('tracking:shipping_history')
    
    return render(request, 'tracking/cancel_shipment.html', {'shipment': shipment})

def generate_qr_code(data):
    qr = qrcode.QRCode(
        version=1,
        error_correction=qrcode.constants.ERROR_CORRECT_L,
        box_size=10,
        border=4,
    )
    qr.add_data(data)
    qr.make(fit=True)
    
    img = qr.make_image(fill_color="black", back_color="white")
    
    buffer = BytesIO()
    img.save(buffer, format='PNG')
    buffer.seek(0)
    img_str = base64.b64encode(buffer.getvalue()).decode()
    return img_str

@login_required
def download_shipping_label(request, tracking_number):
    shipment = get_object_or_404(Shipment, tracking_number=tracking_number)
    
    if shipment.sender != request.user and not request.user.is_staff:
        messages.error(request, "You don't have permission to download this label.")
        return redirect('tracking:tracking_result', tracking_number=tracking_number)
    
    qr_code_img = generate_qr_code(tracking_number)
    
    return render(request, 'tracking/shipping_label.html', {
        'shipment': shipment,
        'qr_code': qr_code_img
    })

@login_required
def staff_counter_booking(request):
    from django.contrib.auth.models import User
    
    if not (request.user.is_staff or request.user.is_superuser):
        messages.error(request, "Only staff members can access the counter booking system.")
        return redirect('services:home')
    
    if request.method == 'POST':
        form = ShipmentForm(request.POST)
        customer_id = request.POST.get('customer_user')
        
        if not customer_id:
            messages.error(request, "Please select a customer.")
            customers = User.objects.filter(is_staff=False).order_by('username')
            return render(request, 'tracking/staff_counter_booking.html', {
                'form': form,
                'customers': customers
            })
        
        try:
            customer = User.objects.get(id=customer_id)
        except User.DoesNotExist:
            messages.error(request, "Invalid customer selection.")
            customers = User.objects.filter(is_staff=False).order_by('username')
            return render(request, 'tracking/staff_counter_booking.html', {
                'form': form,
                'customers': customers
            })
        
        if form.is_valid():
            shipment = form.save(commit=False)
            shipment.sender = customer
            
            base_price = shipment.service.base_price
            weight_cost = shipment.weight * 10
            shipment.price = float(base_price) + float(weight_cost)
            
            shipment.estimated_delivery = datetime.date.today() + datetime.timedelta(days=3)
            
            shipment.save()
            
            TrackingEvent.objects.create(
                shipment=shipment,
                location='Origin Facility',
                description=f'Shipment received at counter by {request.user.get_full_name() or request.user.username}',
                status='pending'
            )
            
            messages.success(request, f"✓ Counter booking created! Tracking Number: {shipment.tracking_number}")
            return redirect('tracking:tracking_result', tracking_number=shipment.tracking_number)
    else:
        form = ShipmentForm()
    
    customers = User.objects.filter(is_staff=False).order_by('username')
    
    return render(request, 'tracking/staff_counter_booking.html', {
        'form': form,
        'customers': customers
    })

