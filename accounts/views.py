"""Views for accounts: registration, role-based login, profile, dashboards, and location AJAX."""

from django.contrib import messages
from django.contrib.auth import login, logout, update_session_auth_hash
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.shortcuts import redirect, render
from django.urls import reverse
from django.views.decorators.http import require_POST

from catalog.models import Offers, Product
from delivery.models import DeliveryPerson
from purchase.models import Purchase, Supplier
from sales.models import Notification, Order, Wishlist
from .decorators import admin_required, customer_required, delivery_required
from .forms import CustomerRegistrationForm, LoginForm, ProfileUpdateForm, StyledPasswordChangeForm
from .models import Area, City, Role, User


def _redirect_url_for_user(user):
    """Determine landing dashboard URL based on user role."""
    if user.is_admin_role:
        return reverse('accounts:admin_dashboard')
    if user.is_delivery_role:
        return reverse('accounts:delivery_dashboard')
    return reverse('accounts:customer_dashboard')


def register_view(request):
    """Register a new Visitor as a Customer with hashed password."""
    if request.user.is_authenticated:
        return redirect('accounts:dashboard_redirect')

    if request.method == 'POST':
        form = CustomerRegistrationForm(request.POST, request.FILES)
        if form.is_valid():
            user = form.save(commit=False)
            customer_role, _ = Role.objects.get_or_create(role_name=Role.CUSTOMER)
            user.role = customer_role
            user.save()
            login(request, user)
            messages.success(request, f'Welcome to The Perfect Wear, {user.first_name}! Your account is ready.')
            return redirect('accounts:customer_dashboard')
        messages.error(request, 'Please correct the errors below to complete registration.')
    else:
        form = CustomerRegistrationForm()

    return render(request, 'accounts/register.html', {'form': form})


def login_view(request):
    """Unified login page redirecting Admin, Customer, and Delivery Person to their dashboards."""
    if request.user.is_authenticated:
        return redirect('accounts:dashboard_redirect')

    next_url = request.GET.get('next') or request.POST.get('next') or ''
    if request.method == 'POST':
        form = LoginForm(request.POST)
        if form.is_valid():
            user = form.cleaned_data['user']
            login(request, user)
            messages.success(request, f'Welcome back, {user.first_name or user.username}!')
            if next_url and next_url.startswith('/'):
                return redirect(next_url)
            return redirect(_redirect_url_for_user(user))
    else:
        form = LoginForm()

    return render(request, 'accounts/login.html', {'form': form, 'next': next_url})


@require_POST
def logout_view(request):
    """Log out the current user via POST and redirect to the storefront home page."""
    logout(request)
    messages.info(request, 'You have been signed out.')
    return redirect('catalog:home')


@login_required
def dashboard_redirect_view(request):
    """Send authenticated users to their respective role dashboard."""
    return redirect(_redirect_url_for_user(request.user))


@login_required
def profile_view(request):
    """Allow any authenticated user to view and update their profile."""
    if request.method == 'POST':
        form = ProfileUpdateForm(request.POST, request.FILES, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, 'Profile updated successfully.')
            return redirect('accounts:profile')
        messages.error(request, 'Please fix the validation errors below.')
    else:
        form = ProfileUpdateForm(instance=request.user)
    return render(request, 'accounts/profile.html', {'form': form})


@login_required
def change_password_view(request):
    """Allow authenticated users to change their password securely."""
    if request.method == 'POST':
        form = StyledPasswordChangeForm(request.user, request.POST)
        if form.is_valid():
            user = form.save()
            update_session_auth_hash(request, user)
            messages.success(request, 'Your password has been updated.')
            return redirect('accounts:profile')
        messages.error(request, 'Could not change password. Check the errors below.')
    else:
        form = StyledPasswordChangeForm(request.user)
    return render(request, 'accounts/change_password.html', {'form': form})


@admin_required
def admin_dashboard(request):
    """Admin overview dashboard with KPIs and quick links."""
    context = {
        'customer_count': User.objects.filter(role__role_name=Role.CUSTOMER).count(),
        'product_count': Product.objects.count(),
        'low_stock_products': Product.objects.filter(quantity__lte=5).select_related('brand', 'sub_category')[:6],
        'low_stock_count': Product.objects.filter(quantity__lte=5).count(),
        'order_count': Order.objects.count(),
        'pending_orders_count': Order.objects.filter(order_status=Order.STATUS_PENDING).count(),
        'supplier_count': Supplier.objects.count(),
        'delivery_person_count': DeliveryPerson.objects.count(),
        'purchase_count': Purchase.objects.count(),
        'recent_orders': Order.objects.select_related('user', 'payment_type').all()[:6],
    }
    return render(request, 'accounts/admin_dashboard.html', context)


@customer_required
def customer_dashboard(request):
    """Customer overview dashboard showing recent orders, wishlist, and notifications."""
    orders = Order.objects.filter(user=request.user).select_related('payment_type')[:5]
    notifications = Notification.objects.filter(user=request.user)[:5]
    context = {
        'recent_orders': orders,
        'total_orders': Order.objects.filter(user=request.user).count(),
        'wishlist_total': Wishlist.objects.filter(user=request.user).count(),
        'active_offers': Offers.objects.all()[:4],
        'notifications': notifications,
    }
    return render(request, 'accounts/customer_dashboard.html', context)


@delivery_required
def delivery_dashboard(request):
    """Delivery Person dashboard showing assigned deliveries."""
    delivery_profile = getattr(request.user, 'delivery_profile', None)
    assigned_orders = (
        Order.objects.filter(delivery_person=delivery_profile).select_related('user', 'payment_type')
        if delivery_profile
        else Order.objects.none()
    )
    context = {
        'delivery_profile': delivery_profile,
        'assigned_orders': assigned_orders[:10],
        'pending_deliveries': assigned_orders.exclude(
            order_status__in=[Order.STATUS_DELIVERED, Order.STATUS_CANCELLED]
        ).count(),
        'completed_deliveries': assigned_orders.filter(order_status=Order.STATUS_DELIVERED).count(),
    }
    return render(request, 'accounts/delivery_dashboard.html', context)


def ajax_cities_by_state(request):
    """Return cities JSON list for a selected state_id."""
    state_id = request.GET.get('state_id')
    cities = City.objects.filter(state_id=state_id).values('city_id', 'city_name') if state_id else []
    return JsonResponse({'cities': list(cities)})


def ajax_areas_by_city(request):
    """Return areas JSON list for a selected city_id."""
    city_id = request.GET.get('city_id')
    areas = Area.objects.filter(city_id=city_id).values('area_pincode', 'area_name') if city_id else []
    return JsonResponse({'areas': list(areas)})
