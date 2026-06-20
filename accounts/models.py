from django.contrib.auth.models import AbstractBaseUser, PermissionsMixin
from django.db import models
from django.utils import timezone
from .managers import CustomUserManager


class CustomUser(AbstractBaseUser, PermissionsMixin):
    ROLE_CHOICES = [
        ('DISTRIBUTOR', 'Distributor'),
        ('ADMIN', 'Admin'),
        ('CUSTOMER', 'Customer'),   # NEW in v2.0
    ]

    email       = models.EmailField(max_length=150, unique=True)
    full_name   = models.CharField(max_length=100)
    phone       = models.CharField(max_length=15, unique=True)
    role        = models.CharField(max_length=20, choices=ROLE_CHOICES, default='DISTRIBUTOR')
    is_active   = models.BooleanField(default=True)
    is_staff    = models.BooleanField(default=False)
    date_joined = models.DateTimeField(auto_now_add=True)

    USERNAME_FIELD  = 'email'
    REQUIRED_FIELDS = ['full_name', 'phone']

    objects = CustomUserManager()

    class Meta:
        verbose_name = 'User'
        verbose_name_plural = 'Users'

    def __str__(self):
        return f'{self.full_name} ({self.email})'


class OTPVerification(models.Model):
    PURPOSE_CHOICES = [
        ('PASSWORD_RESET', 'Password Reset'),
        ('EMAIL_VERIFY', 'Email Verify'),
    ]

    user       = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='otps')
    otp_code   = models.CharField(max_length=64)
    purpose    = models.CharField(max_length=20, choices=PURPOSE_CHOICES)
    created_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField()
    is_used    = models.BooleanField(default=False)
    attempts   = models.IntegerField(default=0)
    ip_address = models.GenericIPAddressField(null=True, blank=True)

    class Meta:
        verbose_name = 'OTP Verification'
        ordering = ['-created_at']

    def is_valid(self):
        return (
            not self.is_used
            and self.expires_at > timezone.now()
            and self.attempts < 3
        )

    def __str__(self):
        return f'OTP for {self.user.email} [{self.purpose}]'


class LoginActivity(models.Model):
    STATUS_CHOICES = [
        ('SUCCESS', 'Success'),
        ('FAILED', 'Failed'),
    ]

    user        = models.ForeignKey(CustomUser, on_delete=models.SET_NULL, null=True, blank=True)
    login_time  = models.DateTimeField(auto_now_add=True)
    ip_address  = models.GenericIPAddressField(null=True, blank=True)
    user_agent  = models.TextField(blank=True)
    status      = models.CharField(max_length=10, choices=STATUS_CHOICES)
    email_tried = models.EmailField(blank=True)

    class Meta:
        verbose_name = 'Login Activity'
        verbose_name_plural = 'Login Activities'
        ordering = ['-login_time']

    def __str__(self):
        return f'{self.email_tried} — {self.status} @ {self.login_time:%Y-%m-%d %H:%M}'
