import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'post_office.settings')
django.setup()

from services.models import Service

services_data = [
    {
        'name': 'Speed Post',
        'slug': 'speed-post',
        'description': 'High-speed postal service for time-sensitive documents and parcels. Guaranteed delivery within 2-3 business days across the country.',
        'icon': 'fas fa-shipping-fast',
        'base_price': 40.00
    },
    {
        'name': 'Registered Mail',
        'slug': 'registered-mail',
        'description': 'Secure mail service with proof of delivery. Ideal for important legal documents and valuable items.',
        'icon': 'fas fa-file-contract',
        'base_price': 25.00
    },
    {
        'name': 'Parcel Service',
        'slug': 'parcel-service',
        'description': 'Economical shipping solution for larger packages. Reliable delivery with tracking support.',
        'icon': 'fas fa-box',
        'base_price': 100.00
    },
    {
        'name': 'International Shipping',
        'slug': 'international-shipping',
        'description': 'Global shipping network covering over 200 countries. Includes customs clearance support and end-to-end tracking.',
        'icon': 'fas fa-globe-americas',
        'base_price': 1500.00
    }
]

for data in services_data:
    service, created = Service.objects.update_or_create(
        slug=data['slug'],
        defaults=data
    )
    if created:
        print(f"Created service: {service.name}")
    else:
        print(f"Updated service: {service.name}")
