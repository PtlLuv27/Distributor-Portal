from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.utils import timezone
from .forms import RegistrationForm, ProfileUpdateForm, ProductForm
from .models import Product
from accounts.utils import generate_otp, send_otp_email


def register(request):
    if request.user.is_authenticated:
        return redirect('distributor_dashboard')

    if request.method == 'POST':
        form = RegistrationForm(request.POST, request.FILES)
        if form.is_valid():
            # Validate at least one product
            has_product = any(
                request.POST.get(f'product_name_{i}', '').strip()
                for i in range(1, 20)
            )
            if not has_product:
                messages.warning(request, 'Please add at least one product before submitting.')
                return render(request, 'distributors/register.html', {'form': form})

            user = form.save()
            profile = user.distributorprofile

            # Save all submitted products
            index = 1
            while f'product_name_{index}' in request.POST:
                name  = request.POST.get(f'product_name_{index}', '').strip()
                price = request.POST.get(f'product_price_{index}', 0)
                gst   = request.POST.get(f'product_gst_{index}', 18)
                desc  = request.POST.get(f'product_desc_{index}', '')
                if name:
                    Product.objects.create(
                        distributor = profile,
                        name        = name,
                        price       = price,
                        gst_percent = gst,
                        description = desc,
                    )
                index += 1

            otp = generate_otp(user, purpose='EMAIL_VERIFY')
            send_otp_email(user, otp)
            messages.success(request, 'Account created! Check your email for a confirmation OTP.')
            return redirect('distributor_login')
        else:
            messages.warning(request, 'Please fix the errors below.')
    else:
        form = RegistrationForm()

    return render(request, 'distributors/register.html', {'form': form})


@login_required
def dashboard(request):
    try:
        profile = request.user.distributorprofile
    except Exception:
        messages.error(request, 'Profile not found.')
        return redirect('distributor_login')

    from customers.models import PurchaseRequest
    stats = {
        'total_products':   profile.products.filter(is_active=True).count(),
        'total_requests':   PurchaseRequest.objects.filter(product__distributor=profile).count(),
        'pending_requests': PurchaseRequest.objects.filter(product__distributor=profile, status='PENDING').count(),
        'accepted_requests': PurchaseRequest.objects.filter(product__distributor=profile, status='ACCEPTED').count(),
    }
    return render(request, 'distributors/dashboard.html', {'profile': profile, 'stats': stats})


@login_required
def profile_edit(request):
    try:
        profile = request.user.distributorprofile
    except Exception:
        messages.error(request, 'Profile not found.')
        return redirect('distributor_login')

    if request.method == 'POST':
        form = ProfileUpdateForm(request.POST, request.FILES, instance=profile, user=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, 'Your profile has been updated successfully.')
            return redirect('distributor_dashboard')
    else:
        form = ProfileUpdateForm(instance=profile, user=request.user)

    return render(request, 'distributors/profile_edit.html', {'form': form, 'profile': profile})


# ─── Product CRUD ──────────────────────────────────────────────────────────────

@login_required
def product_list(request):
    profile = request.user.distributorprofile
    products = profile.products.all().order_by('-created_at')
    return render(request, 'distributors/product_list.html', {
        'products': products,
        'profile': profile,
    })


@login_required
def product_add(request):
    profile = request.user.distributorprofile
    if request.method == 'POST':
        form = ProductForm(request.POST)
        if form.is_valid():
            product = form.save(commit=False)
            product.distributor = profile
            product.save()
            messages.success(request, f'"{product.name}" added successfully.')
            return redirect('product_list')
    else:
        form = ProductForm()
    return render(request, 'distributors/product_form.html', {'form': form, 'action': 'Add'})


@login_required
def product_edit(request, pk):
    profile = request.user.distributorprofile
    product = get_object_or_404(Product, pk=pk, distributor=profile)
    if request.method == 'POST':
        form = ProductForm(request.POST, instance=product)
        if form.is_valid():
            form.save()
            messages.success(request, f'"{product.name}" updated successfully.')
            return redirect('product_list')
    else:
        form = ProductForm(instance=product)
    return render(request, 'distributors/product_form.html', {'form': form, 'action': 'Edit', 'product': product})


@login_required
def product_delete(request, pk):
    profile = request.user.distributorprofile
    product = get_object_or_404(Product, pk=pk, distributor=profile)
    if request.method == 'POST':
        name = product.name
        product.is_active = False   # soft delete
        product.save()
        messages.success(request, f'"{name}" has been removed from your catalogue.')
        return redirect('product_list')
    return render(request, 'distributors/product_confirm_delete.html', {'product': product})


# ─── Purchase Request Management ──────────────────────────────────────────────

@login_required
def request_list(request):
    profile = request.user.distributorprofile
    from customers.models import PurchaseRequest
    requests = PurchaseRequest.objects.filter(
        product__distributor=profile
    ).select_related('product', 'customer__user').order_by('-created_at')
    return render(request, 'distributors/request_list.html', {
        'purchase_requests': requests,
        'profile': profile,
    })


@login_required
def respond_request(request, request_id, action):
    from customers.models import PurchaseRequest, RequestLog
    profile = request.user.distributorprofile
    purchase_request = get_object_or_404(
        PurchaseRequest,
        id=request_id,
        product__distributor=profile
    )

    if purchase_request.status != 'PENDING':
        messages.error(request, 'This request has already been responded to.')
        return redirect('distributor_requests')

    if request.method == 'POST':
        note   = request.POST.get('distributor_note', '').strip()
        status = 'ACCEPTED' if action == 'accept' else 'DENIED'

        purchase_request.status           = status
        purchase_request.distributor_note = note
        purchase_request.responded_at     = timezone.now()
        purchase_request.save()

        RequestLog.objects.create(
            purchase_request = purchase_request,
            event            = status,
            actor            = request.user,
            note             = note,
        )
        messages.success(request, f'Request {status.lower()} successfully.')
        return redirect('distributor_requests')

    return redirect('distributor_requests')
