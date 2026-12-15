"""Admin registration for catalog models."""

from django.contrib import admin
from .models import (
    Brand,
    Category,
    Feature,
    Image,
    Offers,
    Product,
    ProductHasFeature,
    ProductHasOffers,
    SubCategory,
)


class ImageInline(admin.TabularInline):
    model = Image
    extra = 1


class ProductFeatureInline(admin.TabularInline):
    model = ProductHasFeature
    extra = 1


class ProductOfferInline(admin.TabularInline):
    model = ProductHasOffers
    extra = 1


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('category_id', 'category_name', 'company')
    search_fields = ('category_name',)


@admin.register(SubCategory)
class SubCategoryAdmin(admin.ModelAdmin):
    list_display = ('sub_category_id', 'sub_category_name', 'category')
    list_filter = ('category',)
    search_fields = ('sub_category_name',)


@admin.register(Brand)
class BrandAdmin(admin.ModelAdmin):
    list_display = ('brand_id', 'brand_name')
    search_fields = ('brand_name',)


@admin.register(Feature)
class FeatureAdmin(admin.ModelAdmin):
    list_display = ('feature_id', 'feature_type', 'feature_name')
    list_filter = ('feature_type',)
    search_fields = ('feature_name', 'feature_type')


@admin.register(Offers)
class OffersAdmin(admin.ModelAdmin):
    list_display = ('offer_id', 'offer_description', 'discount', 'offer_start_date', 'offer_end_date')
    search_fields = ('offer_description',)


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ('product_id', 'product_name', 'brand', 'sub_category', 'price', 'quantity', 'is_featured')
    list_filter = ('brand', 'sub_category__category', 'is_featured')
    search_fields = ('product_name', 'product_description')
    inlines = [ImageInline, ProductFeatureInline, ProductOfferInline]


admin.site.register(ProductHasFeature)
admin.site.register(ProductHasOffers)
admin.site.register(Image)
