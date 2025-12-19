from django.urls import path
from . import views

app_name = 'services'

urlpatterns = [
    path('', views.home, name='home'),
    path('services/', views.services_list, name='services_list'),
    path('services/calculator/', views.price_calculator, name='price_calculator'),
    path('services/<slug:slug>/', views.service_detail, name='service_detail'),
    path('contact/', views.contact, name='contact'),
    path('staff/dashboard/', views.staff_dashboard, name='staff_dashboard'),
    path('staff/shipment/<str:tracking_number>/update-status/', views.update_shipment_status, name='update_shipment_status'),
]