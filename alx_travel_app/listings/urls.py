from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import ListingViewSet, BookingViewSet, ReviewViewSet
from .views import InitiatePaymentView, VerifyPaymentView

router = DefaultRouter()

router.register(r'listings', ListingViewSet, basename='listing')
router.register(r'bookings', BookingViewSet, basename='booking') 
router.register(r'reviews', ReviewViewSet, basename='review')

urlpatterns = [
    path('', include(router.urls)),

    path('payments/initiate/<uuid:booking_id>/', InitiatePaymentView.as_view(), name='initiate-payment'),
    path('payments/verify/<str:tx_ref>/', VerifyPaymentView.as_view(), name='verify-payment'),
    path('api/payments/verify/<str:tx_ref>/', VerifyPaymentView.as_view(), name='verify-payment'),
]