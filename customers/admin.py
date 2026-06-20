from django.contrib import admin
from .models import CustomerProfile, PurchaseRequest, RequestLog


@admin.register(CustomerProfile)
class CustomerProfileAdmin(admin.ModelAdmin):
    list_display  = ('user', 'created_at')
    search_fields = ('user__email', 'user__full_name')


@admin.register(PurchaseRequest)
class PurchaseRequestAdmin(admin.ModelAdmin):
    list_display  = ('customer', 'product', 'quantity', 'status', 'created_at', 'responded_at')
    list_filter   = ('status',)
    search_fields = ('customer__user__email', 'product__name')
    readonly_fields = ('created_at', 'responded_at')


@admin.register(RequestLog)
class RequestLogAdmin(admin.ModelAdmin):
    list_display  = ('purchase_request', 'event', 'actor', 'created_at')
    list_filter   = ('event',)
    readonly_fields = ('created_at',)
