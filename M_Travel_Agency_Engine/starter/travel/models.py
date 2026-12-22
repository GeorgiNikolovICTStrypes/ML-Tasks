from django.db import models
from django.db.models import Q, F

class Location(models.Model):
    country = models.CharField(max_length=120)
    city = models.CharField(max_length=120)
    street = models.CharField(max_length=150)
    number = models.CharField(max_length=30)
    image_url = models.URLField(blank=True, default='')

class Holiday(models.Model):
    title = models.CharField(max_length=200)
    start_date = models.DateField()
    duration = models.PositiveIntegerField()
    price = models.DecimalField(max_digits=12, decimal_places=2)
    total_capacity = models.PositiveIntegerField()
    location = models.ForeignKey(Location, on_delete=models.PROTECT, related_name='holidays')
    class Meta:
        constraints = [models.CheckConstraint(condition=Q(duration__gt=0),name='holiday_duration_positive'),
                       models.CheckConstraint(condition=Q(price__gte=0),name='holiday_price_nonnegative')]

class Reservation(models.Model):
    contact_name = models.CharField(max_length=140)
    phone_number = models.CharField(max_length=50)
    holiday = models.ForeignKey(Holiday, on_delete=models.PROTECT, related_name='reservations')
    created_at = models.DateTimeField(auto_now_add=True)

class TransferCost(models.Model):
    from_location = models.ForeignKey(Location,on_delete=models.CASCADE,related_name='outbound_transfers')
    to_location = models.ForeignKey(Location,on_delete=models.CASCADE,related_name='inbound_transfers')
    cost = models.DecimalField(max_digits=12,decimal_places=2)
    class Meta:
        constraints = [models.UniqueConstraint(fields=['from_location','to_location'],name='unique_directed_transfer'),
                       models.CheckConstraint(condition=Q(cost__gte=0),name='nonnegative_transfer_cost'),
                       models.CheckConstraint(condition=~Q(from_location=F('to_location')),name='no_self_transfer')]
