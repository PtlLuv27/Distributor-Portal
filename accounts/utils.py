import random
import hashlib
from django.utils import timezone
from datetime import timedelta
from django.core.mail import send_mail
from django.conf import settings
from .models import OTPVerification


def generate_otp(user, purpose='PASSWORD_RESET', ip=None):
    """Generate a 6-digit OTP, store its SHA-256 hash, return plaintext OTP."""
    # Invalidate all previous unused OTPs for this user + purpose
    OTPVerification.objects.filter(
        user=user, purpose=purpose, is_used=False
    ).update(is_used=True)

    raw_otp = str(random.randint(100000, 999999))
    hashed  = hashlib.sha256(raw_otp.encode()).hexdigest()

    OTPVerification.objects.create(
        user       = user,
        otp_code   = hashed,
        purpose    = purpose,
        expires_at = timezone.now() + timedelta(minutes=10),
        ip_address = ip,
    )
    return raw_otp  # plain OTP returned — only hash stored in DB


def verify_otp(user, raw_otp, purpose='PASSWORD_RESET'):
    """
    Verify a submitted OTP.
    Returns (True, 'ok') on success or (False, reason_string) on failure.
    """
    hashed = hashlib.sha256(raw_otp.encode()).hexdigest()
    try:
        record = OTPVerification.objects.filter(
            user=user, purpose=purpose, otp_code=hashed
        ).latest('created_at')
    except OTPVerification.DoesNotExist:
        return False, 'invalid'

    if not record.is_valid():
        if record.attempts >= 3:
            return False, 'locked'
        return False, 'expired_or_used'

    record.is_used = True
    record.save()
    return True, 'ok'


def increment_otp_attempts(user, raw_otp, purpose='PASSWORD_RESET'):
    """Increment attempt counter for a failed OTP entry."""
    hashed = hashlib.sha256(raw_otp.encode()).hexdigest()
    try:
        record = OTPVerification.objects.filter(
            user=user, purpose=purpose, otp_code=hashed, is_used=False
        ).latest('created_at')
        record.attempts += 1
        record.save()
        return record.attempts
    except OTPVerification.DoesNotExist:
        return 0


def send_otp_email(user, otp):
    """Send OTP to user's email via Django's send_mail."""
    try:
        send_mail(
            subject       = 'Your Password Reset OTP — Distributor Portal',
            message       = (
                f'Hello {user.full_name},\n\n'
                f'Your OTP is: {otp}\n\n'
                'This code is valid for 10 minutes. Do not share it with anyone.\n\n'
                'If you did not request this, please ignore this email.\n\n'
                '— Distributor Portal Team'
            ),
            from_email    = settings.EMAIL_HOST_USER,
            recipient_list= [user.email],
            fail_silently = False,
        )
    except Exception:
        # In dev, if email not configured just pass silently
        pass


def send_otp_sms(user, otp):
    """Optionally send OTP via Twilio SMS."""
    if not settings.TWILIO_ENABLED:
        return
    try:
        from twilio.rest import Client
        client = Client(settings.TWILIO_ACCOUNT_SID, settings.TWILIO_AUTH_TOKEN)
        client.messages.create(
            body  = f'Distributor Portal OTP: {otp}. Valid 10 mins. Do not share.',
            from_ = settings.TWILIO_PHONE_NUMBER,
            to    = f'+91{user.phone}',
        )
    except Exception:
        pass
