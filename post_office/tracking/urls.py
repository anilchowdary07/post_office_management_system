from django.urls import path
from . import views

app_name = 'tracking'

urlpatterns = [
    path('', views.track_package, name='track_package'),
    path('result/<str:tracking_number>/', views.tracking_result, name='tracking_result'),
    path('history/', views.shipping_history, name='shipping_history'),
    path('create/', views.create_shipment, name='create_shipment'),
    path('staff/counter-booking/', views.staff_counter_booking, name='staff_counter_booking'),
    path('<str:tracking_number>/edit/', views.edit_shipment, name='edit_shipment'),
    path('<str:tracking_number>/cancel/', views.cancel_shipment, name='cancel_shipment'),
    path('<str:tracking_number>/label/', views.download_shipping_label, name='download_shipping_label'),
]