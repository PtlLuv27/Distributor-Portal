from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import CustomUser, OTPVerification, LoginActivity


@admin.register(CustomUser)
class CustomUserAdmin(UserAdmin):
    model = CustomUser
    list_display  = ('email', 'full_name', 'phone', 'role', 'is_active', 'is_staff', 'date_joined')
    list_filter   = ('role', 'is_active', 'is_staff')
    search_fields = ('email', 'full_name', 'phone')
    ordering      = ('-date_joined',)

    fieldsets = (
        (None,           {'fields': ('email', 'password')}),
        ('Personal Info',{'fields': ('full_name', 'phone', 'role')}),
        ('Permissions',  {'fields': ('is_active', 'is_staff', 'is_superuser', 'groups', 'user_permissions')}),
        ('Important dates', {'fields': ('last_login', 'date_joined')}),
    )
    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('email', 'full_name', 'phone', 'role', 'password1', 'password2', 'is_staff', 'is_active'),
        }),
    )


@admin.register(OTPVerification)
class OTPVerificationAdmin(admin.ModelAdmin):
    list_display  = ('user', 'purpose', 'created_at', 'expires_at', 'is_used', 'attempts')
    list_filter   = ('purpose', 'is_used')
    search_fields = ('user__email',)
    readonly_fields = ('created_at',)


@admin.register(LoginActivity)
class LoginActivityAdmin(admin.ModelAdmin):
    list_display  = ('email_tried', 'status', 'login_time', 'ip_address')
    list_filter   = ('status',)
    search_fields = ('email_tried',)
    readonly_fields = ('login_time',)
