from django.db import models
from django.conf import settings
from .validators import gst_validator

INDIAN_STATES = [
    ('Andhra Pradesh', 'Andhra Pradesh'),
    ('Arunachal Pradesh', 'Arunachal Pradesh'),
    ('Assam', 'Assam'),
    ('Bihar', 'Bihar'),
    ('Chhattisgarh', 'Chhattisgarh'),
    ('Goa', 'Goa'),
    ('Gujarat', 'Gujarat'),
    ('Haryana', 'Haryana'),
    ('Himachal Pradesh', 'Himachal Pradesh'),
    ('Jharkhand', 'Jharkhand'),
    ('Karnataka', 'Karnataka'),
    ('Kerala', 'Kerala'),
    ('Madhya Pradesh', 'Madhya Pradesh'),
    ('Maharashtra', 'Maharashtra'),
    ('Manipur', 'Manipur'),
    ('Meghalaya', 'Meghalaya'),
    ('Mizoram', 'Mizoram'),
    ('Nagaland', 'Nagaland'),
    ('Odisha', 'Odisha'),
    ('Punjab', 'Punjab'),
    ('Rajasthan', 'Rajasthan'),
    ('Sikkim', 'Sikkim'),
    ('Tamil Nadu', 'Tamil Nadu'),
    ('Telangana', 'Telangana'),
    ('Tripura', 'Tripura'),
    ('Uttar Pradesh', 'Uttar Pradesh'),
    ('Uttarakhand', 'Uttarakhand'),
    ('West Bengal', 'West Bengal'),
    ('Andaman and Nicobar Islands', 'Andaman and Nicobar Islands'),
    ('Chandigarh', 'Chandigarh'),
    ('Dadra and Nagar Haveli and Daman and Diu', 'Dadra and Nagar Haveli and Daman and Diu'),
    ('Delhi', 'Delhi'),
    ('Jammu and Kashmir', 'Jammu and Kashmir'),
    ('Ladakh', 'Ladakh'),
    ('Lakshadweep', 'Lakshadweep'),
    ('Puducherry', 'Puducherry'),
]


class DistributorProfile(models.Model):
    BUSINESS_TYPE_CHOICES = [
        ('WHOLESALE', 'Wholesale'),
        ('RETAIL', 'Retail'),
        ('BOTH', 'Both'),
    ]

    user              = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='distributorprofile'
    )
    business_name     = models.CharField(max_length=200)
    business_type     = models.CharField(max_length=20, choices=BUSINESS_TYPE_CHOICES)
    gst_number        = models.CharField(max_length=15, blank=True, null=True, validators=[gst_validator])
    address_line1     = models.CharField(max_length=255)
    city              = models.CharField(max_length=100)
    state             = models.CharField(max_length=100, choices=INDIAN_STATES)
    pin_code          = models.CharField(max_length=6)
    profile_photo     = models.ImageField(upload_to='profiles/', blank=True, null=True)
    is_approved       = models.BooleanField(default=False)
    registration_date = models.DateTimeField(auto_now_add=True)
    last_updated      = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Distributor Profile'

    def __str__(self):
        return f'{self.business_name} — {self.user.full_name}'


class Product(models.Model):
    GST_CHOICES = [
        (0,  '0%'),
        (5,  '5%'),
        (12, '12%'),
        (18, '18%'),
        (28, '28%'),
    ]

    distributor  = models.ForeignKey(
        DistributorProfile,
        on_delete=models.CASCADE,
        related_name='products'
    )
    name         = models.CharField(max_length=100)
    price        = models.DecimalField(max_digits=10, decimal_places=2)
    gst_percent  = models.IntegerField(choices=GST_CHOICES, default=18)
    description  = models.TextField(max_length=255, blank=True)
    is_active    = models.BooleanField(default=True)
    created_at   = models.DateTimeField(auto_now_add=True)
    updated_at   = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Product'
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.name} — {self.distributor.business_name}'

    @property
    def price_with_gst(self):
        from decimal import Decimal
        return self.price * (1 + Decimal(self.gst_percent) / 100)
