from django import forms
from .models import Shipment

class ShipmentForm(forms.ModelForm):
    class Meta:
        model = Shipment
        fields = ['sender_name', 'sender_address', 'sender_phone', 'recipient_name', 'recipient_address', 'recipient_phone', 'service', 'product_name', 'quantity', 'weight']
        widgets = {
            'sender_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Your name'}),
            'sender_address': forms.Textarea(attrs={'class': 'form-control', 'rows': 2, 'placeholder': 'Your address'}),
            'sender_phone': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Your phone number'}),
            'recipient_name': forms.TextInput(attrs={'class': 'form-control'}),
            'recipient_address': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'recipient_phone': forms.TextInput(attrs={'class': 'form-control'}),
            'service': forms.Select(attrs={'class': 'form-select'}),
            'product_name': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'List all items here (e.g.,\n- 2 Books\n- 1 Laptop\n- 3 Shirts)'}),
            'quantity': forms.NumberInput(attrs={'class': 'form-control', 'min': '1'}),
            'weight': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.1'}),
        }

class EditShipmentForm(forms.ModelForm):
    class Meta:
        model = Shipment
        fields = ['sender_name', 'sender_address', 'sender_phone', 'recipient_name', 'recipient_address', 'recipient_phone', 'service', 'product_name', 'quantity', 'weight']
        widgets = {
            'sender_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Your name'}),
            'sender_address': forms.Textarea(attrs={'class': 'form-control', 'rows': 2, 'placeholder': 'Your address'}),
            'sender_phone': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Your phone number'}),
            'recipient_name': forms.TextInput(attrs={'class': 'form-control'}),
            'recipient_address': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'recipient_phone': forms.TextInput(attrs={'class': 'form-control'}),
            'service': forms.Select(attrs={'class': 'form-select'}),
            'product_name': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'List all items here (e.g.,\n- 2 Books\n- 1 Laptop\n- 3 Shirts)'}),
            'quantity': forms.NumberInput(attrs={'class': 'form-control', 'min': '1'}),
            'weight': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.1'}),
        }
