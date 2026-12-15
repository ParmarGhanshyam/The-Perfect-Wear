"""Admin registration for sales models."""

from django.contrib import admin
from .models import (
    Cart,
    FeedbackRating,
    Notification,
    Order,
    OrderDetails,
    OrderReturn,
    OrderReturnDetails,
    PaymentType,
    Wishlist,
)


class OrderDetailsInline(admin.TabularInline):
    model = OrderDetails
    extra = 0


class OrderReturnDetailsInline(admin.TabularInline):
    model = OrderReturnDetails
    extra = 0


@admin.register(PaymentType)
class PaymentTypeAdmin(admin.ModelAdmin):
    list_display = ('payment_id', 'name')


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ('order_id', 'user', 'order_date', 'order_status', 'total_amount', 'payment_status', 'delivery_person')
    list_filter = ('order_status', 'payment_status', 'cancel_order')
    search_fields = ('order_id', 'user__username', 'user__email')
    inlines = [OrderDetailsInline]


@admin.register(OrderReturn)
class OrderReturnAdmin(admin.ModelAdmin):
    list_display = ('order_return_id', 'order', 'return_date', 'status')
    list_filter = ('status',)
    inlines = [OrderReturnDetailsInline]


@admin.register(FeedbackRating)
class FeedbackRatingAdmin(admin.ModelAdmin):
    list_display = ('product', 'user', 'rating', 'feedback_date')
    list_filter = ('rating',)


@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = ('notification_id', 'user', 'title', 'is_read', 'created_at')
    list_filter = ('is_read',)


admin.site.register(OrderDetails)
admin.site.register(OrderReturnDetails)
admin.site.register(Wishlist)
admin.site.register(Cart)
