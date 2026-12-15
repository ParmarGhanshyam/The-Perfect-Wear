"""
Models for the sales app: PaymentType, Order, OrderDetails, OrderReturn,
OrderReturnDetails, Wishlist, Cart, FeedbackRating, and Notification.
"""

from decimal import Decimal
from django.conf import settings
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from catalog.models import Product
from delivery.models import DeliveryPerson


class PaymentType(models.Model):
    """Stores supported payment types such as Cash on Delivery and Online Payment."""

    payment_id = models.AutoField(primary_key=True)
    name = models.CharField(max_length=50, unique=True)

    class Meta:
        db_table = 'payment_type'
        ordering = ['payment_id']

    def __str__(self):
        return self.name


class Order(models.Model):
    """
    Stores customer order details with fixes from the guide:
    Order_Status choices, SGST spelling fix, and nullable Cancel_Date.
    """

    STATUS_PENDING = 'Pending'
    STATUS_CONFIRMED = 'Confirmed'
    STATUS_SHIPPED = 'Shipped'
    STATUS_DELIVERED = 'Delivered'
    STATUS_CANCELLED = 'Cancelled'

    STATUS_CHOICES = [
        (STATUS_PENDING, 'Pending'),
        (STATUS_CONFIRMED, 'Confirmed'),
        (STATUS_SHIPPED, 'Shipped'),
        (STATUS_DELIVERED, 'Delivered'),
        (STATUS_CANCELLED, 'Cancelled'),
    ]

    order_id = models.AutoField(primary_key=True)
    order_date = models.DateTimeField(auto_now_add=True)
    order_status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=STATUS_PENDING)
    total_amount = models.DecimalField(max_digits=12, decimal_places=2)
    delivery_address = models.TextField()
    payment_status = models.BooleanField(default=False)
    payment_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    payment_date = models.DateField(null=True, blank=True)
    cgst = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    sgst = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    cancel_order = models.BooleanField(default=False)
    cancel_reason = models.CharField(max_length=255, blank=True)
    cancel_date = models.DateField(null=True, blank=True)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name='orders')
    payment_type = models.ForeignKey(PaymentType, on_delete=models.PROTECT, related_name='orders')
    delivery_person = models.ForeignKey(
        DeliveryPerson, on_delete=models.SET_NULL, null=True, blank=True, related_name='assigned_orders'
    )

    class Meta:
        db_table = 'orders'
        ordering = ['-order_date', '-order_id']

    @property
    def subtotal(self):
        return (self.total_amount - self.cgst - self.sgst).quantize(Decimal('0.01'))

    def __str__(self):
        return f'Order #{self.order_id} ({self.order_status})'


class OrderDetails(models.Model):
    """Stores line items of an Order with composite uniqueness (Fix #5)."""

    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='details')
    product = models.ForeignKey(Product, on_delete=models.PROTECT, related_name='order_lines')
    quantity = models.PositiveIntegerField()
    price = models.DecimalField(max_digits=10, decimal_places=2)

    class Meta:
        db_table = 'order_details'
        verbose_name_plural = 'Order Details'
        unique_together = ('order', 'product')

    @property
    def line_total(self):
        return self.price * self.quantity

    def __str__(self):
        return f'{self.order} - {self.product.product_name} x {self.quantity}'


class OrderReturn(models.Model):
    """Stores customer order return requests (Data Dictionary: Order_Return)."""

    STATUS_REQUESTED = 'Requested'
    STATUS_APPROVED = 'Approved'
    STATUS_REJECTED = 'Rejected'

    RETURN_STATUS_CHOICES = [
        (STATUS_REQUESTED, 'Requested'),
        (STATUS_APPROVED, 'Approved'),
        (STATUS_REJECTED, 'Rejected'),
    ]

    order_return_id = models.AutoField(primary_key=True)
    return_date = models.DateField(auto_now_add=True)
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='returns')
    status = models.CharField(max_length=20, choices=RETURN_STATUS_CHOICES, default=STATUS_REQUESTED)

    class Meta:
        db_table = 'order_return'
        ordering = ['-return_date', '-order_return_id']

    def __str__(self):
        return f'Return #{self.order_return_id} for Order #{self.order_id}'


class OrderReturnDetails(models.Model):
    """Stores returned items and quantities (Data Dictionary: Order_Return_Details)."""

    order_return = models.ForeignKey(OrderReturn, on_delete=models.CASCADE, related_name='details')
    product = models.ForeignKey(Product, on_delete=models.PROTECT, related_name='order_return_lines')
    quantity = models.PositiveIntegerField()
    reason = models.CharField(max_length=255, blank=True)

    class Meta:
        db_table = 'order_return_details'
        verbose_name_plural = 'Order Return Details'
        unique_together = ('order_return', 'product')

    def __str__(self):
        return f'{self.order_return} - {self.product.product_name} ({self.quantity})'


class Wishlist(models.Model):
    """Stores customer wishlist items (Data Dictionary: Wishlist)."""

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='wishlist_items')
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='wishlisted_by')
    added_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'wishlist'
        unique_together = ('user', 'product')
        ordering = ['-added_at']

    def __str__(self):
        return f'{self.user.username} - {self.product.product_name}'


class Cart(models.Model):
    """Stores customer shopping cart items (Data Dictionary: Cart)."""

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='cart_items')
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='in_carts')
    quantity = models.PositiveIntegerField(default=1)
    date_time = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'cart'
        unique_together = ('user', 'product')
        ordering = ['-date_time']

    @property
    def unit_price(self):
        return self.product.get_discounted_price()

    @property
    def line_total(self):
        return self.unit_price * self.quantity

    def __str__(self):
        return f'{self.user.username}: {self.product.product_name} ({self.quantity})'


class FeedbackRating(models.Model):
    """Stores customer feedback and ratings per product (Data Dictionary: Feedback_Rating)."""

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='feedbacks')
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='feedback_ratings')
    feedback_description = models.TextField(blank=True)
    feedback_date = models.DateField(auto_now_add=True)
    rating = models.DecimalField(
        max_digits=3,
        decimal_places=1,
        validators=[MinValueValidator(1), MaxValueValidator(5)],
    )

    class Meta:
        db_table = 'feedback_rating'
        unique_together = ('user', 'product')
        ordering = ['-feedback_date']

    def __str__(self):
        return f'{self.product.product_name} - {self.rating}/5 by {self.user.username}'


class Notification(models.Model):
    """Stores user notifications for order, delivery, and admin alerts (Guide Fix #7)."""

    notification_id = models.AutoField(primary_key=True)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='notifications')
    title = models.CharField(max_length=150)
    message = models.TextField()
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'notification'
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.user.username}: {self.title}'
