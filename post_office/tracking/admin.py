from django.contrib import admin
from django.utils.html import format_html
from .models import Shipment, TrackingEvent

class TrackingEventInline(admin.TabularInline):
    model = TrackingEvent
    extra = 0
    readonly_fields = ('timestamp', 'status', 'location', 'description')
    can_delete = False
    fields = ('status', 'location', 'description', 'timestamp')

@admin.register(Shipment)
class ShipmentAdmin(admin.ModelAdmin):
    list_display = ('tracking_number_badge', 'sender_info', 'recipient_name', 'status_badge', 'service_name', 'price_display', 'created_at_short')
    list_filter = ('current_status', 'service', 'created_at')
    search_fields = ('tracking_number', 'recipient_name', 'recipient_phone', 'sender__username', 'sender__email')
    readonly_fields = ('tracking_number', 'created_at', 'updated_at', 'shipment_summary')
    inlines = [TrackingEventInline]
    date_hierarchy = 'created_at'
    
    fieldsets = (
        ('📦 Tracking Information', {
            'fields': ('tracking_number', 'shipment_summary', 'current_status', 'current_location')
        }),
        ('👤 Customer Account', {
            'fields': ('sender',),
            'classes': ('collapse',)
        }),
        ('📤 Sender (From) Information', {
            'fields': ('sender_name', 'sender_address', 'sender_phone')
        }),
        ('🏠 Recipient (To) Information', {
            'fields': ('recipient_name', 'recipient_phone', 'recipient_address')
        }),
        ('📮 Package Details', {
            'fields': ('service', 'product_name', 'quantity', 'weight', 'price', 'estimated_delivery')
        }),
        ('📅 Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )

    actions = ['mark_as_picked_up', 'mark_as_in_transit', 'mark_as_out_for_delivery', 'mark_as_delivered', 'mark_as_failed', 'mark_as_cancelled']

    def shipment_summary(self, obj):
        return format_html(
            '<div style="background: #f8f9fa; padding: 12px; border-radius: 4px;">'
            '<p><strong>Status:</strong> {} | <strong>Location:</strong> {}</p>'
            '<p><strong>Created:</strong> {} | <strong>Est. Delivery:</strong> {}</p>'
            '</div>',
            obj.get_current_status_display(),
            obj.current_location,
            obj.created_at.strftime('%b %d, %Y %H:%M'),
            obj.estimated_delivery.strftime('%b %d, %Y') if obj.estimated_delivery else 'N/A'
        )
    shipment_summary.short_description = 'Shipment Status Summary'

    def tracking_number_badge(self, obj):
        return format_html(
            '<span style="background: #007bff; color: white; padding: 4px 12px; border-radius: 20px; font-weight: bold;">{}</span>',
            obj.tracking_number
        )
    tracking_number_badge.short_description = 'Tracking #'

    def sender_info(self, obj):
        return format_html(
            '<div><strong>{}</strong><br/><small>{}</small></div>',
            obj.sender.get_full_name() or obj.sender.username,
            obj.sender.email
        )
    sender_info.short_description = 'Sender'

    def status_badge(self, obj):
        status_colors = {
            'pending': '#ffc107',
            'picked_up': '#17a2b8',
            'in_transit': '#007bff',
            'out_for_delivery': '#6f42c1',
            'delivered': '#28a745',
            'failed': '#dc3545',
            'cancelled': '#6c757d'
        }
        color = status_colors.get(obj.current_status, '#6c757d')
        return format_html(
            '<span style="background: {}; color: white; padding: 4px 12px; border-radius: 12px; font-weight: bold;">{}</span>',
            color,
            obj.get_current_status_display()
        )
    status_badge.short_description = 'Status'

    def service_name(self, obj):
        return obj.service.name if obj.service else 'N/A'
    service_name.short_description = 'Service'

    def price_display(self, obj):
        price_str = f'₹{float(obj.price):.2f}'
        return format_html('<span style="color: #28a745; font-weight: bold;">{}</span>', price_str)
    price_display.short_description = 'Price'

    def created_at_short(self, obj):
        return obj.created_at.strftime('%b %d, %Y')
    created_at_short.short_description = 'Date'

    def _create_event_for_queryset(self, queryset, status, description):
        for shipment in queryset:
            if shipment.current_status != status:
                shipment.current_status = status
                shipment.save()
                TrackingEvent.objects.create(
                    shipment=shipment,
                    status=status,
                    location=shipment.current_location,
                    description=description
                )

    def mark_as_picked_up(self, request, queryset):
        self._create_event_for_queryset(queryset, 'picked_up', 'Package picked up from sender by staff')
        self.message_user(request, f'✓ {queryset.count()} shipment(s) marked as Picked Up')
    mark_as_picked_up.short_description = "📤 Mark as Picked Up"

    def mark_as_in_transit(self, request, queryset):
        self._create_event_for_queryset(queryset, 'in_transit', 'Package is in transit to destination')
        self.message_user(request, f'✓ {queryset.count()} shipment(s) marked as In Transit')
    mark_as_in_transit.short_description = "🚛 Mark as In Transit"

    def mark_as_out_for_delivery(self, request, queryset):
        self._create_event_for_queryset(queryset, 'out_for_delivery', 'Package is out for delivery')
        self.message_user(request, f'✓ {queryset.count()} shipment(s) marked as Out for Delivery')
    mark_as_out_for_delivery.short_description = "🚚 Mark as Out for Delivery"

    def mark_as_delivered(self, request, queryset):
        self._create_event_for_queryset(queryset, 'delivered', 'Package delivered successfully')
        self.message_user(request, f'✓ {queryset.count()} shipment(s) marked as Delivered')
    mark_as_delivered.short_description = "✅ Mark as Delivered"

    def mark_as_failed(self, request, queryset):
        self._create_event_for_queryset(queryset, 'failed', 'Delivery failed - will retry')
        self.message_user(request, f'✓ {queryset.count()} shipment(s) marked as Delivery Failed')
    mark_as_failed.short_description = "❌ Mark as Delivery Failed"

    def mark_as_cancelled(self, request, queryset):
        self._create_event_for_queryset(queryset, 'cancelled', 'Shipment cancelled')
        self.message_user(request, f'✓ {queryset.count()} shipment(s) marked as Cancelled')
    mark_as_cancelled.short_description = "🚫 Mark as Cancelled"

@admin.register(TrackingEvent)
class TrackingEventAdmin(admin.ModelAdmin):
    list_display = ('shipment_link', 'status_badge', 'location', 'timestamp_short')
    list_filter = ('status', 'timestamp')
    search_fields = ('shipment__tracking_number', 'location')
    date_hierarchy = 'timestamp'
    readonly_fields = ('shipment', 'status', 'location', 'description', 'timestamp')

    def shipment_link(self, obj):
        return format_html(
            '<a href="/admin/tracking/shipment/{}/change/">{}</a>',
            obj.shipment.id,
            obj.shipment.tracking_number
        )
    shipment_link.short_description = 'Shipment'

    def status_badge(self, obj):
        status_colors = {
            'pending': '#ffc107',
            'picked_up': '#17a2b8',
            'in_transit': '#007bff',
            'out_for_delivery': '#6f42c1',
            'delivered': '#28a745',
            'failed': '#dc3545',
            'cancelled': '#6c757d'
        }
        color = status_colors.get(obj.status, '#6c757d')
        return format_html(
            '<span style="background: {}; color: white; padding: 4px 12px; border-radius: 12px; font-weight: bold;">{}</span>',
            color,
            obj.get_status_display()
        )
    status_badge.short_description = 'Status'

    def timestamp_short(self, obj):
        return obj.timestamp.strftime('%b %d, %Y %H:%M')
    timestamp_short.short_description = 'Time'
