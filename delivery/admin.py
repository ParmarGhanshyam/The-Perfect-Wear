"""Admin registration for delivery models."""

from django.contrib import admin
from .models import DeliveryPerson, DeliveryPersonDetails


@admin.register(DeliveryPerson)
class DeliveryPersonAdmin(admin.ModelAdmin):
    list_display = ('delivery_id', 'user', 'doj')


@admin.register(DeliveryPersonDetails)
class DeliveryPersonDetailsAdmin(admin.ModelAdmin):
    list_display = ('delivery_person_id', 'name', 'phone', 'vehicle_number', 'delivery')
