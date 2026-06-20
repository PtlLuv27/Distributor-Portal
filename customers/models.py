from django.db import models
from django.conf import settings


class CustomerProfile(models.Model):
    user       = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='customerprofile'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Customer Profile'

    def __str__(self):
        return f'{self.user.full_name} ({self.user.email})'


class PurchaseRequest(models.Model):
    STATUS_CHOICES = [
        ('PENDING',  'Pending'),
        ('ACCEPTED', 'Accepted'),
        ('DENIED',   'Denied'),
    ]

    customer         = models.ForeignKey(CustomerProfile, on_delete=models.CASCADE, related_name='purchaserequests')
    product          = models.ForeignKey('distributors.Product', on_delete=models.CASCADE, related_name='purchase_requests')
    quantity         = models.PositiveIntegerField(default=1)
    customer_note    = models.TextField(max_length=500, blank=True)
    distributor_note = models.TextField(max_length=500, blank=True)
    status           = models.CharField(max_length=10, choices=STATUS_CHOICES, default='PENDING')
    created_at       = models.DateTimeField(auto_now_add=True)
    responded_at     = models.DateTimeField(null=True, blank=True)

    class Meta:
        verbose_name = 'Purchase Request'
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.customer.user.full_name} → {self.product.name} [{self.status}]'

    @property
    def total_price(self):
        return self.product.price_with_gst * self.quantity


class RequestLog(models.Model):
    EVENT_CHOICES = [
        ('PENDING',  'Submitted'),
        ('ACCEPTED', 'Accepted'),
        ('DENIED',   'Denied'),
    ]

    purchase_request = models.ForeignKey(PurchaseRequest, on_delete=models.CASCADE, related_name='logs')
    event            = models.CharField(max_length=10, choices=EVENT_CHOICES)
    actor            = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL, null=True, blank=True
    )
    note       = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Request Log'
        ordering = ['-created_at']

    def __str__(self):
        return f'[{self.event}] {self.purchase_request} @ {self.created_at:%Y-%m-%d %H:%M}'
