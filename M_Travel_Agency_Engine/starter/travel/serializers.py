from rest_framework import serializers
from .models import Location

class LocationSerializer(serializers.ModelSerializer):
    imageUrl = serializers.URLField(source='image_url', allow_blank=True, required=False)
    class Meta:
        model=Location
        fields=['id','country','city','street','number','imageUrl']
        read_only_fields=['id']

class LocationUpdateSerializer(LocationSerializer):
    id = serializers.IntegerField(min_value=1)

# EXAM WORK: HolidayWriteSerializer, HolidayResponseSerializer,
# ReservationWriteSerializer, ReservationResponseSerializer.
# Response objects MUST use nested Location/Holiday DTOs, not bare IDs.
