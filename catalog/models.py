"""
Models for the catalog app: Category, SubCategory, Brand, Feature,
ProductHasFeature, Offers, Product, ProductHasOffers, and Image.
"""

from decimal import Decimal
from django.db import models
from django.utils import timezone
from accounts.models import Company


class Category(models.Model):
    """Stores garment categories (Data Dictionary: Category)."""

    category_id = models.AutoField(primary_key=True)
    category_name = models.CharField(max_length=100, unique=True)
    category_description = models.TextField(blank=True)
    company = models.ForeignKey(Company, on_delete=models.SET_NULL, null=True, blank=True, related_name='categories')

    class Meta:
        db_table = 'category'
        verbose_name_plural = 'Categories'
        ordering = ['category_name']

    def __str__(self):
        return self.category_name


class SubCategory(models.Model):
    """Stores sub-categories under a Category (Data Dictionary: Sub-Category)."""

    sub_category_id = models.AutoField(primary_key=True)
    sub_category_name = models.CharField(max_length=100)
    sub_category_description = models.TextField(blank=True)
    category = models.ForeignKey(Category, on_delete=models.CASCADE, related_name='sub_categories')

    class Meta:
        db_table = 'sub_category'
        verbose_name_plural = 'Sub-Categories'
        unique_together = ('sub_category_name', 'category')
        ordering = ['category__category_name', 'sub_category_name']

    def __str__(self):
        return f'{self.category.category_name} - {self.sub_category_name}'


class Brand(models.Model):
    """Stores garment brand details (Data Dictionary: Brand)."""

    brand_id = models.AutoField(primary_key=True)
    brand_name = models.CharField(max_length=100, unique=True)

    class Meta:
        db_table = 'brand'
        ordering = ['brand_name']

    def __str__(self):
        return self.brand_name


class Feature(models.Model):
    """Stores garment features such as Size, Color, or Fabric (Data Dictionary: Feature)."""

    feature_id = models.AutoField(primary_key=True)
    feature_name = models.CharField(max_length=100)
    feature_type = models.CharField(max_length=100)

    class Meta:
        db_table = 'feature'
        unique_together = ('feature_name', 'feature_type')
        ordering = ['feature_type', 'feature_name']

    def __str__(self):
        return f'{self.feature_type}: {self.feature_name}'


class Offers(models.Model):
    """Stores promotional discount offers (Data Dictionary: Offers)."""

    offer_id = models.AutoField(primary_key=True)
    offer_start_date = models.DateField()
    offer_end_date = models.DateField()
    offer_description = models.CharField(max_length=255)
    discount = models.DecimalField(max_digits=5, decimal_places=2, help_text='Discount percentage (e.g. 15.00 for 15%)')
    company = models.ForeignKey(Company, on_delete=models.SET_NULL, null=True, blank=True, related_name='offers')

    class Meta:
        db_table = 'offers'
        verbose_name_plural = 'Offers'
        ordering = ['-offer_start_date']

    @property
    def is_active(self):
        today = timezone.localdate()
        return self.offer_start_date <= today <= self.offer_end_date

    def __str__(self):
        return f'{self.offer_description} ({self.discount}% off)'


class Product(models.Model):
    """Stores product details, stock quantity, brand, and sub-category (Data Dictionary: Product)."""

    product_id = models.AutoField(primary_key=True)
    product_name = models.CharField(max_length=150)
    product_description = models.TextField()
    price = models.DecimalField(max_digits=10, decimal_places=2)
    quantity = models.PositiveIntegerField(default=0)
    brand = models.ForeignKey(Brand, on_delete=models.PROTECT, related_name='products')
    sub_category = models.ForeignKey(SubCategory, on_delete=models.PROTECT, related_name='products')
    features = models.ManyToManyField(Feature, through='ProductHasFeature', related_name='products')
    offers = models.ManyToManyField(Offers, through='ProductHasOffers', related_name='products')
    is_featured = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'product'
        ordering = ['-created_at', 'product_name']

    def get_active_offer(self):
        """Return the highest-discount active offer for today, or None."""
        today = timezone.localdate()
        return (
            self.offers.filter(offer_start_date__lte=today, offer_end_date__gte=today)
            .order_by('-discount')
            .first()
        )

    def get_discounted_price(self):
        """Return final unit price after applying the best active offer."""
        offer = self.get_active_offer()
        if not offer:
            return self.price
        discount_factor = (Decimal('100') - offer.discount) / Decimal('100')
        return (self.price * discount_factor).quantize(Decimal('0.01'))

    def primary_image(self):
        """Return the primary product Image or the first image if available."""
        return self.images.filter(is_primary=True).first() or self.images.first()

    def average_rating(self):
        """Return average customer rating rounded to 1 decimal, or 0.0."""
        agg = self.feedback_ratings.aggregate(avg=models.Avg('rating'))
        val = agg['avg']
        return round(float(val), 1) if val is not None else 0.0

    def __str__(self):
        return self.product_name


class ProductHasFeature(models.Model):
    """Composite join table linking Product and Feature (Data Dictionary: Product_Has_Feature)."""

    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='product_features')
    feature = models.ForeignKey(Feature, on_delete=models.CASCADE, related_name='feature_products')

    class Meta:
        db_table = 'product_has_feature'
        unique_together = ('product', 'feature')

    def __str__(self):
        return f'{self.product.product_name} - {self.feature}'


class ProductHasOffers(models.Model):
    """Composite join table linking Product and Offers (Data Dictionary: Product_Has_Offers)."""

    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='product_offers')
    offer = models.ForeignKey(Offers, on_delete=models.CASCADE, related_name='offer_products')

    class Meta:
        db_table = 'product_has_offers'
        verbose_name_plural = 'Product Offers'
        unique_together = ('product', 'offer')

    def __str__(self):
        return f'{self.product.product_name} -> {self.offer.offer_description}'


class Image(models.Model):
    """Stores product images using an ImageField (Data Dictionary Fix #2)."""

    image_id = models.AutoField(primary_key=True)
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='images')
    offer = models.ForeignKey(Offers, on_delete=models.SET_NULL, null=True, blank=True, related_name='images')
    image = models.ImageField(upload_to='products/')
    alt_text = models.CharField(max_length=150, blank=True)
    is_primary = models.BooleanField(default=False)

    class Meta:
        db_table = 'image'
        ordering = ['-is_primary', 'image_id']

    def __str__(self):
        return f'Image for {self.product.product_name}'
