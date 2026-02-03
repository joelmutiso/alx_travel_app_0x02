import uuid
import requests
from rest_framework import viewsets, status
from .models import Listing, Booking, Review, Payment
from .serializers import ListingSerializer, BookingSerializer, ReviewSerializer
from django.conf import settings
from rest_framework.views import APIView
from rest_framework.response import Response
from .tasks import send_payment_confirmation_email

class ListingViewSet(viewsets.ModelViewSet):
    """ViewSet for viewing and editing travel listings."""
    queryset = Listing.objects.all()
    serializer_class = ListingSerializer

class BookingViewSet(viewsets.ModelViewSet):
    """ViewSet for managing property bookings."""
    serializer_class = BookingSerializer
    
    def get_queryset(self):
        queryset = Booking.objects.all()
        # Allows you to use ?listing_id=UUID in the URL
        listing_id = self.request.query_params.get('listing_id')
        if listing_id:
            queryset = queryset.filter(listing_id=listing_id)
        return queryset
    
class ReviewViewSet(viewsets.ModelViewSet):
    """ViewSet for handling user reviews and ratings."""
    queryset = Review.objects.all()
    serializer_class = ReviewSerializer

class InitiatePaymentView(APIView):
    def post(self, request, booking_id):
        try:
            booking = Booking.objects.get(booking_id=booking_id)
            
            # 1. Prepare Chapa Payload
            # Chapa requires a unique tx_ref. We'll use a combination of booking ID and timestamp.
            tx_ref = f"tx-{booking_id}-{uuid.uuid4().hex[:5]}"
            
            payload = {
                "amount": str(booking.total_price),
                "currency": "ETB",
                "email": "customer@example.com", # In a real app, use booking.user.email
                "first_name": "Guest",
                "last_name": "User",
                "tx_ref": tx_ref,
                "callback_url": "http://127.0.0.1:8000/api/payments/verify/" + tx_ref + "/",
                "return_url": "http://localhost:3000/booking-success/", # Where user goes after paying
            }
            
            headers = {
                "Authorization": f"Bearer {settings.CHAPA_SECRET_KEY}"
            }

            # 2. Call Chapa API
            response = requests.post("https://api.chapa.co/v1/transaction/initialize", json=payload, headers=headers)
            res_data = response.json()

            if res_data['status'] == 'success':
                # 3. Create Payment Record
                Payment.objects.create(
                    booking=booking,
                    transaction_id=tx_ref,
                    amount=booking.total_price,
                    status='Pending'
                )
                return Response({"checkout_url": res_data['data']['checkout_url']}, status=status.HTTP_200_OK)
            
            return Response({"error": "Payment initialization failed"}, status=status.HTTP_400_BAD_REQUEST)

        except Booking.DoesNotExist:
            return Response({"error": "Booking not found"}, status=status.HTTP_404_NOT_FOUND)

class VerifyPaymentView(APIView):
    """
    Verifies payment with Chapa, updates local DB status, and triggers background email.
    """
    def get(self, request, tx_ref):
        # 1. Verify the transaction with Chapa
        chapa_url = f"https://api.chapa.co/v1/transaction/verify/{tx_ref}"
        headers = {
            "Authorization": f"Bearer {settings.CHAPA_SECRET_KEY}"
        }

        try:
            response = requests.get(chapa_url, headers=headers)
            data = response.json()

            if response.status_code == 200 and data.get("status") == "success":
                
                # 2. UPDATE LOCAL DATABASE STATUS ------------------------------
                try:
                    payment = Payment.objects.get(transaction_id=tx_ref)
                    payment.status = 'Completed'
                    payment.save()
                except Payment.DoesNotExist:
                    # Log this error in a real app, but don't fail the request
                    print(f"Warning: Payment record for {tx_ref} not found locally.")
                # --------------------------------------------------------------

                # 3. Extract user info 
                # (Ideally, get this from the 'payment.booking.user.email' if available)
                user_email = data.get("data", {}).get("email", "customer@example.com")
                
                # 4. 🚀 TRIGGER THE CELERY TASK
                # This happens instantly, while the email sends in the background
                send_payment_confirmation_email.delay(user_email, tx_ref)

                return Response({
                    "message": "Payment successful",
                    "data": data
                }, status=status.HTTP_200_OK)

            else:
                return Response({
                    "message": "Payment verification failed",
                    "error": data.get("message", "Unknown error")
                }, status=status.HTTP_400_BAD_REQUEST)

        except requests.exceptions.RequestException as e:
            return Response({"message": "Connection error", "details": str(e)}, status=status.HTTP_503_SERVICE_UNAVAILABLE)