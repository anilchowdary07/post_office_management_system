from django.db import models

# Create your models here.

class Service(models.Model):
    name = models.CharField(max_length=100)
    slug = models.SlugField(unique=True)
    description = models.TextField()
    icon = models.CharField(max_length=50, help_text="FontAwesome icon class (e.g., 'fas fa-envelope')")
    image = models.ImageField(upload_to='services/', blank=True, null=True)
    base_price = models.DecimalField(max_digits=10, decimal_places=2, help_text="Starting price for the service")
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.name

