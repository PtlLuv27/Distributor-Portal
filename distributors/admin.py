from django.contrib import admin
from .models import DistributorProfile


@admin.register(DistributorProfile)
class DistributorProfileAdmin(admin.ModelAdmin):
    list_display   = ('business_name', 'user', 'business_type', 'city', 'state', 'is_approved', 'registration_date')
    list_filter    = ('business_type', 'is_approved', 'state')
    search_fields  = ('business_name', 'user__email', 'user__full_name', 'gst_number')
    readonly_fields = ('registration_date', 'last_updated')
    actions        = ['approve_distributors', 'suspend_distributors']

    @admin.action(description='Approve selected distributors')
    def approve_distributors(self, request, queryset):
        for profile in queryset:
            profile.is_approved = True
            profile.user.is_active = True
            profile.user.save()
            profile.save()
        self.message_user(request, f'{queryset.count()} distributor(s) approved.')

    @admin.action(description='Suspend selected distributors')
    def suspend_distributors(self, request, queryset):
        for profile in queryset:
            profile.is_approved = False
            profile.user.is_active = False
            profile.user.save()
            profile.save()
        self.message_user(request, f'{queryset.count()} distributor(s) suspended.')
