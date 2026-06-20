from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth import get_user_model
from .forms import LoginForm, ForgotPasswordForm, OTPVerifyForm, ResetPasswordForm
from .models import LoginActivity
from .utils import generate_otp, verify_otp, send_otp_email, send_otp_sms, increment_otp_attempts

User = get_user_model()


def distributor_login(request):
    if request.user.is_authenticated:
        return redirect('distributor_dashboard')

    if request.method == 'POST':
        form = LoginForm(request.POST)
        if form.is_valid():
            email    = form.cleaned_data['email']
            password = form.cleaned_data['password']
            remember = form.cleaned_data.get('remember_me', False)
            user     = authenticate(request, email=email, password=password)

            if user and user.role == 'DISTRIBUTOR':
                if not user.is_active:
                    messages.warning(request, 'Your account has been suspended. Please contact support.')
                    return render(request, 'accounts/distributor_login.html', {'form': form})
                login(request, user)
                if not remember:
                    request.session.set_expiry(0)
                LoginActivity.objects.create(
                    user=user, status='SUCCESS',
                    ip_address=request.META.get('REMOTE_ADDR'),
                    user_agent=request.META.get('HTTP_USER_AGENT', ''),
                    email_tried=email,
                )
                return redirect('distributor_dashboard')
            else:
                LoginActivity.objects.create(
                    user=None, status='FAILED',
                    ip_address=request.META.get('REMOTE_ADDR'),
                    user_agent=request.META.get('HTTP_USER_AGENT', ''),
                    email_tried=email,
                )
                messages.error(request, 'Invalid email or password. Please try again.')
    else:
        form = LoginForm()

    return render(request, 'accounts/distributor_login.html', {'form': form})


def admin_login(request):
    if request.user.is_authenticated and request.user.role == 'ADMIN':
        return redirect('admin_dashboard')

    if request.method == 'POST':
        form = LoginForm(request.POST)
        if form.is_valid():
            email    = form.cleaned_data['email']
            password = form.cleaned_data['password']
            user     = authenticate(request, email=email, password=password)

            if user and user.role == 'ADMIN':
                login(request, user)
                LoginActivity.objects.create(
                    user=user, status='SUCCESS',
                    ip_address=request.META.get('REMOTE_ADDR'),
                    user_agent=request.META.get('HTTP_USER_AGENT', ''),
                    email_tried=email,
                )
                return redirect('admin_dashboard')
            else:
                messages.error(request, 'Invalid credentials or insufficient permissions.')
    else:
        form = LoginForm()

    return render(request, 'accounts/admin_login.html', {'form': form})


def logout_view(request):
    logout(request)
    messages.info(request, 'You have been logged out.')
    return redirect('distributor_login')


def forgot_password(request):
    if request.method == 'POST':
        form = ForgotPasswordForm(request.POST)
        if form.is_valid():
            email = form.cleaned_data['email']
            try:
                user = User.objects.get(email=email)
                otp  = generate_otp(user, purpose='PASSWORD_RESET', ip=request.META.get('REMOTE_ADDR'))
                send_otp_email(user, otp)
                send_otp_sms(user, otp)
                request.session['reset_user_id'] = user.pk
                messages.info(request, 'A 6-digit OTP has been sent to your email / mobile.')
                return redirect('verify_otp')
            except User.DoesNotExist:
                messages.error(request, 'No account found with that email address.')
    else:
        form = ForgotPasswordForm()

    return render(request, 'accounts/forgot_password.html', {'form': form})


def verify_otp_view(request):
    user_id = request.session.get('reset_user_id')
    if not user_id:
        return redirect('forgot_password')

    try:
        user = User.objects.get(pk=user_id)
    except User.DoesNotExist:
        return redirect('forgot_password')

    if request.method == 'POST':
        form = OTPVerifyForm(request.POST)
        if form.is_valid():
            raw_otp = form.cleaned_data['otp']
            success, reason = verify_otp(user, raw_otp, purpose='PASSWORD_RESET')

            if success:
                request.session['otp_verified'] = True
                return redirect('reset_password')
            else:
                attempts = increment_otp_attempts(user, raw_otp, purpose='PASSWORD_RESET')
                if reason == 'locked' or attempts >= 3:
                    messages.error(request, 'Too many attempts. Please wait 15 minutes and try again.')
                else:
                    messages.error(request, 'Invalid or expired OTP. Please try again.')
    else:
        form = OTPVerifyForm()

    return render(request, 'accounts/verify_otp.html', {'form': form})


def reset_password(request):
    if not request.session.get('otp_verified'):
        return redirect('forgot_password')

    user_id = request.session.get('reset_user_id')
    try:
        user = User.objects.get(pk=user_id)
    except User.DoesNotExist:
        return redirect('forgot_password')

    if request.method == 'POST':
        form = ResetPasswordForm(request.POST)
        if form.is_valid():
            user.set_password(form.cleaned_data['new_password'])
            user.save()
            del request.session['otp_verified']
            del request.session['reset_user_id']
            # Auto-login after reset
            login(request, user, backend='accounts.backends.EmailBackend')
            messages.success(request, 'Password reset successfully. Welcome back!')
            return redirect('distributor_dashboard')
    else:
        form = ResetPasswordForm()

    return render(request, 'accounts/reset_password.html', {'form': form})


@login_required
def admin_dashboard(request):
    if request.user.role != 'ADMIN':
        messages.error(request, 'Access denied.')
        return redirect('homepage')

    from distributors.models import DistributorProfile
    distributors = DistributorProfile.objects.select_related('user').all().order_by('-registration_date')

    if request.method == 'POST':
        action     = request.POST.get('action')
        profile_id = request.POST.get('profile_id')
        try:
            profile = DistributorProfile.objects.get(pk=profile_id)
            if action == 'approve':
                profile.is_approved = True
                profile.user.is_active = True
                profile.user.save()
                profile.save()
                messages.success(request, f'{profile.user.full_name} has been approved.')
            elif action == 'suspend':
                profile.is_approved = False
                profile.user.is_active = False
                profile.user.save()
                profile.save()
                messages.warning(request, f'{profile.user.full_name} has been suspended.')
        except DistributorProfile.DoesNotExist:
            messages.error(request, 'Distributor not found.')
        return redirect('admin_dashboard')

    from distributors.models import Product
    from customers.models import CustomerProfile, PurchaseRequest

    stats = {
        'total_distributors': distributors.count(),
        'approved':           distributors.filter(is_approved=True).count(),
        'pending':            distributors.filter(is_approved=False, user__is_active=True).count(),
        'suspended':          distributors.filter(user__is_active=False).count(),
        'total_customers':    CustomerProfile.objects.count(),
        'total_products':     Product.objects.filter(is_active=True).count(),
        'pending_requests':   PurchaseRequest.objects.filter(status='PENDING').count(),
        'total_requests':     PurchaseRequest.objects.count(),
    }
    return render(request, 'accounts/admin_dashboard.html', {
        'distributors': distributors,
        'stats': stats,
    })


@login_required
def admin_customers(request):
    if request.user.role != 'ADMIN':
        return redirect('homepage')

    from customers.models import CustomerProfile
    customers = CustomerProfile.objects.select_related('user').annotate(
        request_count=__import__('django').db.models.Count('purchaserequests')
    ).order_by('-created_at')

    return render(request, 'admin/customer_list.html', {'customers': customers})


@login_required
def admin_products(request):
    if request.user.role != 'ADMIN':
        return redirect('homepage')

    from distributors.models import Product
    products = Product.objects.select_related('distributor__user').order_by('-created_at')
    return render(request, 'admin/admin_product_list.html', {'products': products})


@login_required
def admin_request_logs(request):
    if request.user.role != 'ADMIN':
        return redirect('homepage')

    from customers.models import RequestLog
    from distributors.models import DistributorProfile

    logs = RequestLog.objects.select_related(
        'purchase_request__product__distributor',
        'purchase_request__customer__user',
        'actor'
    ).order_by('-created_at')

    event     = request.GET.get('event', '')
    dist_id   = request.GET.get('distributor', '')
    date_from = request.GET.get('date_from', '')
    date_to   = request.GET.get('date_to', '')

    if event:
        logs = logs.filter(event=event)
    if dist_id:
        logs = logs.filter(purchase_request__product__distributor__id=dist_id)
    if date_from:
        logs = logs.filter(created_at__date__gte=date_from)
    if date_to:
        logs = logs.filter(created_at__date__lte=date_to)

    distributors = DistributorProfile.objects.filter(is_approved=True).select_related('user')

    return render(request, 'admin/request_logs.html', {
        'logs':         logs,
        'distributors': distributors,
        'filters': {
            'event': event, 'distributor': dist_id,
            'date_from': date_from, 'date_to': date_to,
        },
    })
