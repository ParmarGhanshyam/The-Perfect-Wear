"""Role-based access control decorators for The Perfect Wear."""

from functools import wraps
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect


def _role_required(check_fn, error_msg):
    """Build a decorator enforcing login and a role predicate."""

    def decorator(view_func):
        @login_required
        @wraps(view_func)
        def _wrapped_view(request, *args, **kwargs):
            if check_fn(request.user):
                return view_func(request, *args, **kwargs)
            messages.error(request, error_msg)
            return redirect('accounts:dashboard_redirect')

        return _wrapped_view

    return decorator


admin_required = _role_required(
    lambda user: user.is_admin_role,
    'Access denied: Admin privileges are required to view that page.',
)

customer_required = _role_required(
    lambda user: user.is_customer_role,
    'Access denied: Customer account is required to view that page.',
)

delivery_required = _role_required(
    lambda user: user.is_delivery_role,
    'Access denied: Delivery Person account is required to view that page.',
)
