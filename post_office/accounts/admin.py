from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.contrib.auth.models import User
from django.utils.html import format_html
from .models import UserProfile

class UserProfileInline(admin.StackedInline):
    model = UserProfile
    can_delete = False
    fields = ('phone', 'address', 'image', 'image_preview')
    readonly_fields = ('image_preview',)

    def image_preview(self, obj):
        if obj.image:
            return format_html(
                '<img src="{}" width="100" height="100" style="border-radius: 8px;" />',
                obj.image.url
            )
        return "No photo"
    image_preview.short_description = 'Photo Preview'

class CustomUserAdmin(BaseUserAdmin):
    inlines = (UserProfileInline,)
    list_display = ('username', 'email_display', 'name_display', 'is_staff_badge', 'is_active_badge', 'date_joined_short')
    list_filter = ('is_staff', 'is_active', 'date_joined')
    search_fields = ('username', 'email', 'first_name', 'last_name')

    def email_display(self, obj):
        return format_html(
            '<a href="mailto:{}">{}</a>',
            obj.email,
            obj.email
        )
    email_display.short_description = 'Email'

    def name_display(self, obj):
        return obj.get_full_name() or obj.username
    name_display.short_description = 'Full Name'

    def is_staff_badge(self, obj):
        if obj.is_staff:
            return format_html(
                '<span style="background: #007bff; color: white; padding: 4px 12px; border-radius: 12px; font-weight: bold;">👤 Staff</span>'
            )
        return format_html(
            '<span style="background: #6c757d; color: white; padding: 4px 12px; border-radius: 12px; font-weight: bold;">User</span>'
        )
    is_staff_badge.short_description = 'Role'

    def is_active_badge(self, obj):
        if obj.is_active:
            return format_html(
                '<span style="background: #28a745; color: white; padding: 4px 12px; border-radius: 12px; font-weight: bold;">✓ Active</span>'
            )
        return format_html(
            '<span style="background: #dc3545; color: white; padding: 4px 12px; border-radius: 12px; font-weight: bold;">✗ Inactive</span>'
        )
    is_active_badge.short_description = 'Status'

    def date_joined_short(self, obj):
        return obj.date_joined.strftime('%b %d, %Y')
    date_joined_short.short_description = 'Joined'

admin.site.unregister(User)
admin.site.register(User, CustomUserAdmin)

@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ('user_display', 'phone', 'image_preview')
    search_fields = ('user__username', 'user__email', 'phone')
    readonly_fields = ('user', 'image_preview')

    def user_display(self, obj):
        return format_html(
            '<strong>{}</strong><br/><small>{}</small>',
            obj.user.get_full_name() or obj.user.username,
            obj.user.email
        )
    user_display.short_description = 'User'

    def image_preview(self, obj):
        if obj.image:
            return format_html(
                '<img src="{}" width="150" height="150" style="border-radius: 8px;" />',
                obj.image.url
            )
        return "No photo uploaded"
    image_preview.short_description = 'Profile Photo'


