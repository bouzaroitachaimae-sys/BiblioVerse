from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import User, Notification, PasswordResetToken


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display = ['username','email','first_name','last_name','role','is_active']
    list_filter  = ['role','is_active','is_staff']
    fieldsets    = BaseUserAdmin.fieldsets + (('BiblioVerse', {'fields': ('role','avatar','phone')}),)


@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = ['user','notif_type','message','is_read','created_at']
    list_filter  = ['notif_type','is_read']


@admin.register(PasswordResetToken)
class PasswordResetTokenAdmin(admin.ModelAdmin):
    list_display = ['user','token','expires_at','created_at']
