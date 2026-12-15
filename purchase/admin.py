"""Admin registration for purchase models."""

from django.contrib import admin
from .models import Purchase, PurchaseDetails, PurchaseReturn, PurchaseReturnDetails, Supplier


class PurchaseDetailsInline(admin.TabularInline):
    model = PurchaseDetails
    extra = 1


class PurchaseReturnDetailsInline(admin.TabularInline):
    model = PurchaseReturnDetails
    extra = 1


@admin.register(Supplier)
class SupplierAdmin(admin.ModelAdmin):
    list_display = ('supplier_id', 'first_name', 'last_name', 'email_id', 'mobile_no')
    search_fields = ('first_name', 'last_name', 'email_id')


@admin.register(Purchase)
class PurchaseAdmin(admin.ModelAdmin):
    list_display = ('purchase_id', 'purchase_name', 'supplier', 'order_date', 'total_price', 'gst', 'status')
    list_filter = ('status', 'order_date')
    inlines = [PurchaseDetailsInline]


@admin.register(PurchaseReturn)
class PurchaseReturnAdmin(admin.ModelAdmin):
    list_display = ('purchase_return_id', 'purchase', 'return_date')
    inlines = [PurchaseReturnDetailsInline]


admin.site.register(PurchaseDetails)
admin.site.register(PurchaseReturnDetails)
