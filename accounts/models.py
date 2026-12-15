"""
Models for the accounts app: location hierarchy (State, City, Area),
Company, Role, and custom User model.
"""

from django.contrib.auth.models import AbstractUser
from django.db import models


class State(models.Model):
    """Stores state details (Data Dictionary: state)."""

    state_id = models.AutoField(primary_key=True)
    state_name = models.CharField(max_length=60, unique=True)

    class Meta:
        db_table = 'state'
        ordering = ['state_name']

    def __str__(self):
        return self.state_name


class City(models.Model):
    """Stores city details linked to a State (Data Dictionary: City)."""

    city_id = models.AutoField(primary_key=True)
    city_name = models.CharField(max_length=60)
    state = models.ForeignKey(State, on_delete=models.CASCADE, related_name='cities')

    class Meta:
        db_table = 'city'
        verbose_name_plural = 'Cities'
        unique_together = ('city_name', 'state')
        ordering = ['city_name']

    def __str__(self):
        return f'{self.city_name}, {self.state.state_name}'


class Area(models.Model):
    """Stores area details with pincode as primary key (Data Dictionary: Area)."""

    area_pincode = models.CharField(max_length=10, primary_key=True)
    area_name = models.CharField(max_length=100)
    city = models.ForeignKey(City, on_delete=models.CASCADE, related_name='areas')

    class Meta:
        db_table = 'area'
        ordering = ['area_name']

    def __str__(self):
        return f'{self.area_name} ({self.area_pincode})'


class Company(models.Model):
    """Stores company details for Yug Fashion / The Perfect Wear (Data Dictionary: Company)."""

    company_id = models.AutoField(primary_key=True)
    company_name = models.CharField(max_length=100)
    company_address = models.CharField(max_length=255)
    # Stored as CharField instead of Int(10) per document fix #3
    company_mobile_no = models.CharField(max_length=15)
    gst_no = models.CharField(max_length=20)
    company_email_id = models.EmailField(max_length=100)
    area = models.ForeignKey(Area, on_delete=models.PROTECT, related_name='companies', null=True, blank=True)

    class Meta:
        db_table = 'company'
        verbose_name_plural = 'Companies'

    def __str__(self):
        return self.company_name


class Role(models.Model):
    """Stores user roles: Admin, Customer, Delivery Person (Data Dictionary: Role)."""

    ADMIN = 'Admin'
    CUSTOMER = 'Customer'
    DELIVERY_PERSON = 'Delivery Person'

    role_id = models.AutoField(primary_key=True)
    role_name = models.CharField(max_length=30, unique=True)
    company = models.ForeignKey(Company, on_delete=models.SET_NULL, null=True, blank=True, related_name='roles')

    class Meta:
        db_table = 'role'
        ordering = ['role_id']

    def __str__(self):
        return self.role_name


class User(AbstractUser):
    """
    Custom User model extending Django's AbstractUser with hashed passwords,
    DOB, phone, address, profile image, Role, and Area.
    """

    email = models.EmailField(unique=True)
    dob = models.DateField(null=True, blank=True)
    phone = models.CharField(max_length=15, blank=True)
    address = models.TextField(blank=True)
    profile_image = models.ImageField(upload_to='profiles/', null=True, blank=True)
    role = models.ForeignKey(Role, on_delete=models.SET_NULL, null=True, blank=True, related_name='users')
    area = models.ForeignKey(Area, on_delete=models.SET_NULL, null=True, blank=True, related_name='users')

    class Meta:
        db_table = 'users'

    @property
    def role_name(self):
        """Return normalized role name or fallback based on superuser status."""
        if self.role:
            return self.role.role_name
        if self.is_superuser:
            return Role.ADMIN
        return ''

    @property
    def is_admin_role(self):
        return self.is_superuser or self.role_name == Role.ADMIN

    @property
    def is_customer_role(self):
        return self.role_name == Role.CUSTOMER

    @property
    def is_delivery_role(self):
        return self.role_name == Role.DELIVERY_PERSON

    def __str__(self):
        full_name = self.get_full_name().strip()
        return full_name or self.username
