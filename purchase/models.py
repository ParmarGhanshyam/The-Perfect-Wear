"""
Models for the purchase app: Supplier, Purchase, PurchaseDetails,
PurchaseReturn, and PurchaseReturnDetails.
"""

from django.db import models
from accounts.models import Company
from catalog.models import Product


class Supplier(models.Model):
    """Stores garment supplier details (Data Dictionary: Supplier)."""

    supplier_id = models.AutoField(primary_key=True)
    first_name = models.CharField(max_length=60)
    last_name = models.CharField(max_length=60)
    email_id = models.EmailField(max_length=100)
    # Stored as CharField instead of Int(10) per document fix #3
    mobile_no = models.CharField(max_length=15)
    address = models.TextField()
    company = models.ForeignKey(Company, on_delete=models.SET_NULL, null=True, blank=True, related_name='suppliers')

    class Meta:
        db_table = 'supplier'
        ordering = ['first_name', 'last_name']

    @property
    def full_name(self):
        return f'{self.first_name} {self.last_name}'.strip()

    def __str__(self):
        return self.full_name


class Purchase(models.Model):
    """
    Stores supplier purchase orders with explicit purchase_id PK (Fix #4).
    status=True means stock has been received into inventory.
    """

    purchase_id = models.AutoField(primary_key=True)
    purchase_name = models.CharField(max_length=150)
    purchase_order_description = models.TextField(blank=True)
    order_date = models.DateField()
    total_price = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    status = models.BooleanField(default=False, help_text='True when purchase is received and stock updated')
    gst = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    supplier = models.ForeignKey(Supplier, on_delete=models.PROTECT, related_name='purchases')

    class Meta:
        db_table = 'purchase'
        ordering = ['-order_date', '-purchase_id']

    def __str__(self):
        return f'PO-{self.purchase_id}: {self.purchase_name}'


class PurchaseDetails(models.Model):
    """Stores line items of a Purchase (Data Dictionary: Purchase_Details)."""

    purchase = models.ForeignKey(Purchase, on_delete=models.CASCADE, related_name='details')
    product = models.ForeignKey(Product, on_delete=models.PROTECT, related_name='purchase_lines')
    price = models.DecimalField(max_digits=10, decimal_places=2)
    quantity = models.PositiveIntegerField()

    class Meta:
        db_table = 'purchase_details'
        verbose_name_plural = 'Purchase Details'
        unique_together = ('purchase', 'product')

    @property
    def line_total(self):
        return self.price * self.quantity

    def __str__(self):
        return f'{self.purchase} - {self.product.product_name} ({self.quantity})'


class PurchaseReturn(models.Model):
    """Stores purchase return header records (Data Dictionary: Purchase_Return)."""

    purchase_return_id = models.AutoField(primary_key=True)
    purchase = models.ForeignKey(Purchase, on_delete=models.SET_NULL, null=True, blank=True, related_name='returns')
    return_date = models.DateField()

    class Meta:
        db_table = 'purchase_return'
        ordering = ['-return_date', '-purchase_return_id']

    def __str__(self):
        return f'PR-{self.purchase_return_id} ({self.return_date})'


class PurchaseReturnDetails(models.Model):
    """Stores line items returned to a supplier (Data Dictionary: Purchase_Return_Details)."""

    purchase_return = models.ForeignKey(PurchaseReturn, on_delete=models.CASCADE, related_name='details')
    product = models.ForeignKey(Product, on_delete=models.PROTECT, related_name='purchase_return_lines')
    quantity = models.PositiveIntegerField()
    reason = models.CharField(max_length=255)

    class Meta:
        db_table = 'purchase_return_details'
        verbose_name_plural = 'Purchase Return Details'
        unique_together = ('purchase_return', 'product')

    def __str__(self):
        return f'{self.purchase_return} - {self.product.product_name} ({self.quantity})'
