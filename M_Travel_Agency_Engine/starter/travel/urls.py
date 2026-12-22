from django.urls import path
from .views import HolidaysCollection, HolidayDetail, LocationsCollection, LocationDetail, ReservationsCollection, ReservationDetail, RouteOptimizerView

urlpatterns = [
    path('holidays', HolidaysCollection.as_view()),
    path('holidays/<int:holiday_id>', HolidayDetail.as_view()),
    path('locations', LocationsCollection.as_view()),
    path('locations/<int:location_id>', LocationDetail.as_view()),
    path('reservations', ReservationsCollection.as_view()),
    path('reservations/<int:reservation_id>', ReservationDetail.as_view()),
    path('routes/optimize', RouteOptimizerView.as_view()),
]
