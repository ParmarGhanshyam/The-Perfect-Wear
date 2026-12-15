"""
Models for the delivery app: DeliveryPerson and DeliveryPersonDetails.
"""

from django.conf import settings
from django.db import models


class DeliveryPerson(models.Model):
    """Stores delivery staff account mapping and joining date (Data Dictionary: Delivery_Person)."""

    delivery_id = models.AutoField(primary_key=True)
    doj = models.DateField(verbose_name='Date of Joining')
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='delivery_profile')

    class Meta:
        db_table = 'delivery_person'
        ordering = ['-delivery_id']

    def __str__(self):
        return f'{self.user.get_full_name() or self.user.username} (ID: {self.delivery_id})'


class DeliveryPersonDetails(models.Model):
    """Stores delivery person profile details and photo (Data Dictionary: Delivery_Person_Details)."""

    delivery_person_id = models.AutoField(primary_key=True)
    image = models.ImageField(upload_to='delivery_persons/', null=True, blank=True)
    name = models.CharField(max_length=100)
    phone = models.CharField(max_length=15, blank=True)
    vehicle_number = models.CharField(max_length=30, blank=True)
    delivery = models.OneToOneField(DeliveryPerson, on_delete=models.CASCADE, related_name='details')

    class Meta:
        db_table = 'delivery_person_details'
        verbose_name_plural = 'Delivery Person Details'

    def __str__(self):
        return self.name
