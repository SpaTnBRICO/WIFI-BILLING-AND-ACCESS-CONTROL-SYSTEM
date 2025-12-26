from django.urls import path
from . import views


urlpatterns = [
    # 1. Landing Page: Display dynamic packages & voucher login form
    path('connect_net/', views.connected, name='connected'),

    # 2. Payment Initiation: Triggered by the "Pay Now" JS fetch
    path('initiate-payment/', views.initiate_payment, name='initiate_payment'),

    # 3. Status Polling: JS checks this every 2 seconds during the "Processing" phase
    path('check-status/', views.check_payment_status, name='check_status'),

    # 4. Success Page: Displays the voucher, QR code, and countdown timer
    path('connected/<int:transaction_id>/', views.success, name='success'),

    # 5. Voucher Login: Handles the "Connect Now" button for users who already have a code
    path('process-voucher/', views.process_voucher, name='process_voucher'),
    
    # 6. (Optional) Manual Logout: To end a session and free up device slots
    #path('logout/', views.log_user_out, name='logout'),
]