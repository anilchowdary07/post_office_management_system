from django.contrib import admin
from django.utils.html import format_html
from .models import Service

@admin.register(Service)
class ServiceAdmin(admin.ModelAdmin):
    list_display = ('service_name', 'price_display', 'active_badge', 'description_short', 'updated_at_short')
    list_filter = ('is_active', 'created_at')
    search_fields = ('name', 'description')
    prepopulated_fields = {'slug': ('name',)}
    readonly_fields = ('created_at', 'updated_at', 'service_info')

    fieldsets = (
        ('📮 Service Information', {
            'fields': ('name', 'slug', 'service_info')
        }),
        ('💰 Pricing', {
            'fields': ('base_price',)
        }),
        ('📝 Details', {
            'fields': ('description',)
        }),
        ('🔧 Settings', {
            'fields': ('is_active',)
        }),
        ('📅 Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )

    def service_name(self, obj):
        return format_html(
            '<strong style="font-size: 1.1em;">{}</strong><br/><small class="text-muted">{}</small>',
            obj.name,
            obj.slug
        )
    service_name.short_description = 'Service Name'

    def price_display(self, obj):
        price_str = f'₹{float(obj.base_price):.2f}'
        return format_html(
            '<span style="background: #28a745; color: white; padding: 6px 12px; border-radius: 12px; font-weight: bold;">{}</span>',
            price_str
        )
    price_display.short_description = 'Base Price'

    def active_badge(self, obj):
        if obj.is_active:
            return format_html(
                '<span style="background: #28a745; color: white; padding: 4px 12px; border-radius: 12px; font-weight: bold;">✓ Active</span>'
            )
        return format_html(
            '<span style="background: #dc3545; color: white; padding: 4px 12px; border-radius: 12px; font-weight: bold;">✗ Inactive</span>'
        )
    active_badge.short_description = 'Status'

    def description_short(self, obj):
        desc = obj.description[:50] if obj.description else 'No description'
        return desc + ('...' if len(obj.description or '') > 50 else '')
    description_short.short_description = 'Description'

    def updated_at_short(self, obj):
        return obj.updated_at.strftime('%b %d, %Y')
    updated_at_short.short_description = 'Last Updated'

    def service_info(self, obj):
        price_str = f'₹{float(obj.base_price):.2f}'
        status_str = 'Active ✓' if obj.is_active else 'Inactive ✗'
        return format_html(
            '<div style="background: #f8f9fa; padding: 12px; border-radius: 4px;">'
            '<p><strong>Service Name:</strong> {}</p>'
            '<p><strong>Base Price:</strong> {}</p>'
            '<p><strong>Status:</strong> {}</p>'
            '</div>',
            obj.name,
            price_str,
            status_str
        )
    service_info.short_description = 'Service Summary'

