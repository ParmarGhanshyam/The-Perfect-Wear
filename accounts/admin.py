"""Admin registration for accounts models."""

from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import Area, City, Company, Role, State, User


@admin.register(State)
class StateAdmin(admin.ModelAdmin):
    list_display = ('state_id', 'state_name')
    search_fields = ('state_name',)


@admin.register(City)
class CityAdmin(admin.ModelAdmin):
    list_display = ('city_id', 'city_name', 'state')
    list_filter = ('state',)
    search_fields = ('city_name',)


@admin.register(Area)
class AreaAdmin(admin.ModelAdmin):
    list_display = ('area_pincode', 'area_name', 'city')
    list_filter = ('city__state', 'city')
    search_fields = ('area_pincode', 'area_name')


@admin.register(Company)
class CompanyAdmin(admin.ModelAdmin):
    list_display = ('company_id', 'company_name', 'company_mobile_no', 'gst_no', 'company_email_id')
    search_fields = ('company_name', 'gst_no')


@admin.register(Role)
class RoleAdmin(admin.ModelAdmin):
    list_display = ('role_id', 'role_name', 'company')


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display = ('username', 'email', 'first_name', 'last_name', 'role', 'is_active', 'is_staff')
    list_filter = ('role', 'is_active', 'is_staff')
    fieldsets = BaseUserAdmin.fieldsets + (
        ('The Perfect Wear Profile', {'fields': ('dob', 'phone', 'address', 'profile_image', 'role', 'area')}),
    )
