"""Template context processor exposing shared navigation categories and user counters."""

from catalog.models import Category


def store_context(request):
    """Provide top-level categories, cart count, wishlist count, and unread notifications."""
    nav_categories = Category.objects.prefetch_related('sub_categories').all()[:6]
    cart_count = 0
    wishlist_count = 0
    unread_notifications = 0

    if request.user.is_authenticated:
        # Import lazily to avoid circular imports during startup
        from sales.models import Cart, Notification, Wishlist

        cart_count = Cart.objects.filter(user=request.user).count()
        wishlist_count = Wishlist.objects.filter(user=request.user).count()
        unread_notifications = Notification.objects.filter(user=request.user, is_read=False).count()

    return {
        'nav_categories': nav_categories,
        'cart_count': cart_count,
        'wishlist_count': wishlist_count,
        'unread_notifications': unread_notifications,
    }
