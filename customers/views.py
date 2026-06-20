from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth import authenticate, login
from django.contrib.auth.decorators import login_required
from .forms import CustomerRegistrationForm, PurchaseRequestForm
from .models import CustomerProfile, PurchaseRequest, RequestLog
from distributors.models import Product, DistributorProfile


def homepage(request):
    """Public product catalogue — no login required."""
    query        = request.GET.get('q', '').strip()
    distributor  = request.GET.get('distributor', '')
    state_filter = request.GET.get('state', '')

    products = Product.objects.filter(
        is_active=True,
        distributor__is_approved=True,
    ).select_related('distributor__user')

    if query:
        products = products.filter(name__icontains=query)
    if distributor:
        products = products.filter(distributor__id=distributor)
    if state_filter:
        products = products.filter(distributor__state=state_filter)

    distributors = DistributorProfile.objects.filter(is_approved=True).order_by('business_name')

    return render(request, 'customers/homepage.html', {
        'products':     products.order_by('-created_at'),
        'distributors': distributors,
        'query':        query,
        'selected_dist': distributor,
        'selected_state': state_filter,
    })


def customer_register(request):
    if request.user.is_authenticated:
        return redirect('customer_dashboard')

    if request.method == 'POST':
        form = CustomerRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user, backend='accounts.backends.EmailBackend')
            messages.success(request, 'Welcome! Your account has been created.')
            return redirect('customer_dashboard')
    else:
        form = CustomerRegistrationForm()

    return render(request, 'customers/customer_register.html', {'form': form})


def customer_login(request):
    if request.user.is_authenticated and request.user.role == 'CUSTOMER':
        return redirect('customer_dashboard')

    if request.method == 'POST':
        email    = request.POST.get('email', '')
        password = request.POST.get('password', '')
        user     = authenticate(request, email=email, password=password)

        if user and user.role == 'CUSTOMER':
            if not user.is_active:
                messages.warning(request, 'Your account has been suspended.')
                return redirect('customer_login')
            login(request, user)
            return redirect('customer_dashboard')
        else:
            messages.error(request, 'Invalid email or password.')

    return render(request, 'customers/customer_login.html')


@login_required
def customer_dashboard(request):
    if request.user.role != 'CUSTOMER':
        return redirect('distributor_dashboard')

    profile  = request.user.customerprofile
    requests = PurchaseRequest.objects.filter(
        customer=profile
    ).select_related('product__distributor').order_by('-created_at')

    stats = {
        'total':    requests.count(),
        'pending':  requests.filter(status='PENDING').count(),
        'accepted': requests.filter(status='ACCEPTED').count(),
        'denied':   requests.filter(status='DENIED').count(),
    }
    return render(request, 'customers/customer_dashboard.html', {
        'profile':  profile,
        'requests': requests,
        'stats':    stats,
    })


@login_required
def request_product(request, product_id):
    if request.user.role != 'CUSTOMER':
        return redirect('homepage')

    product  = get_object_or_404(Product, id=product_id, is_active=True, distributor__is_approved=True)
    profile  = request.user.customerprofile

    if request.method == 'POST':
        form = PurchaseRequestForm(request.POST)
        if form.is_valid():
            pr = PurchaseRequest.objects.create(
                customer      = profile,
                product       = product,
                quantity      = form.cleaned_data['quantity'],
                customer_note = form.cleaned_data.get('customer_note', ''),
                status        = 'PENDING',
            )
            RequestLog.objects.create(
                purchase_request = pr,
                event            = 'PENDING',
                actor            = request.user,
                note             = 'Request submitted by customer.',
            )
            messages.success(request, f'Your request for "{product.name}" has been submitted.')
            return redirect('customer_dashboard')
    else:
        form = PurchaseRequestForm()

    return render(request, 'customers/request_product.html', {
        'product': product,
        'form':    form,
    })
