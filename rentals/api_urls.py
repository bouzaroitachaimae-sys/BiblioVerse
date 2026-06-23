from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import RentalViewSet, ReservationViewSet

router = DefaultRouter()
router.register('rentals',      RentalViewSet,      basename='rental')
router.register('reservations', ReservationViewSet, basename='reservation')

urlpatterns = [path('', include(router.urls))]
