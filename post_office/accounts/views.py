from django.shortcuts import render, redirect
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .forms import UserLoginForm, UserRegisterForm, UserUpdateForm, ProfileUpdateForm
from tracking.models import Shipment

# Create your views here.

def login_view(request):
    if request.user.is_authenticated:
        return redirect('services:home')
        
    if request.method == 'POST':
        form = UserLoginForm(request, data=request.POST)
        if form.is_valid():
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            user = authenticate(username=username, password=password)
            if user is not None:
                login(request, user)
                messages.success(request, f"Welcome back, {username}!")
                return redirect('services:home')
            else:
                messages.error(request, "Invalid username or password.")
        else:
            messages.error(request, "Invalid username or password.")
    else:
        form = UserLoginForm()
    
    return render(request, 'accounts/login.html', {'form': form})

def register_view(request):
    if request.user.is_authenticated:
        return redirect('services:home')

    if request.method == 'POST':
        form = UserRegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, f"Account created successfully! Welcome, {user.username}!")
            return redirect('services:home')
        else:
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, f"{field}: {error}")
    else:
        form = UserRegisterForm()

    return render(request, 'accounts/register.html', {'form': form})

def logout_view(request):
    logout(request)
    messages.info(request, "You have successfully logged out.")
    return redirect('accounts:login')

@login_required
def profile_view(request):
    # Ensure UserProfile exists
    try:
        request.user.userprofile
    except UserProfile.DoesNotExist:
        UserProfile.objects.create(user=request.user)
    
    user_shipments = Shipment.objects.filter(sender=request.user).order_by('-created_at')
    
    total_shipments = user_shipments.count()
    in_transit = user_shipments.filter(current_status__in=['picked_up', 'in_transit', 'out_for_delivery']).count()
    delivered = user_shipments.filter(current_status='delivered').count()
    recent_events = user_shipments[:5]
    
    context = {
        'total_shipments': total_shipments,
        'in_transit': in_transit,
        'delivered': delivered,
        'recent_events': recent_events,
    }
    
    return render(request, 'accounts/profile.html', context)

from .models import UserProfile

@login_required
def edit_profile(request):
    # Ensure UserProfile exists
    try:
        profile = request.user.userprofile
    except UserProfile.DoesNotExist:
        profile = UserProfile.objects.create(user=request.user)

    if request.method == 'POST':
        u_form = UserUpdateForm(request.POST, instance=request.user)
        p_form = ProfileUpdateForm(request.POST, request.FILES, instance=profile)
        if u_form.is_valid() and p_form.is_valid():
            u_form.save()
            p_form.save()
            messages.success(request, f'Your account has been updated!')
            return redirect('accounts:profile')
    else:
        u_form = UserUpdateForm(instance=request.user)
        p_form = ProfileUpdateForm(instance=profile)

    context = {
        'u_form': u_form,
        'p_form': p_form
    }

    return render(request, 'accounts/edit_profile.html', context)

def password_reset_view(request):
    return render(request, 'accounts/password_reset.html')
