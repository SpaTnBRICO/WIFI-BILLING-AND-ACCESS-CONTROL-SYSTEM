from django.shortcuts import render, get_object_or_404, redirect
import datetime
from django.utils import timezone
import time
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
import json
from .models import WiFiPackage, Transaction, Voucher, ActiveSession, Subscriber
from .mpesa_utils import lipa_na_mpesa_push

# Create your views here.
def connected(request):
	# Fetch all packages from the DB
	packages = WiFiPackage.objects.all().order_by('price')
	return render(request, "netgate/connected.html", {
		'packages': packages,
		})

@csrf_exempt
def initiate_payment(request):
    if request.method == "POST":
        try:
            data = json.loads(request.body)
            package_id = data.get('package_id')
            phone = data.get('phone', '').strip()

            # 1. Validate Package
            package = WiFiPackage.objects.get(id=package_id)
            
            # 2. Format Phone Number (Ensuring it starts with 254)
            if phone.startswith('0'):
                phone = '254' + phone[1:]
            elif phone.startswith('+'):
                phone = phone.replace('+', '')

            # 3. Trigger Real M-Pesa STK Push
            # We pass phone, amount, and a description
            mpesa_response = lipa_na_mpesa_push(phone, int(package.price), "NetGuard WiFi")

            # Check if Safaricom accepted the request
            if mpesa_response.get('ResponseCode') == '0':
                checkout_id = mpesa_response.get('CheckoutRequestID')
                
                # 4. Create Transaction with the real Safaricom Reference
                transaction = Transaction.objects.create(
                    reference=checkout_id, # This links the callback to this record
                    phone=phone,
                    package=package,
                    amount=package.price,
                    status='PENDING'
                )
                
                return JsonResponse({
                    'success': True, 
                    'transaction_id': transaction.id,
                    'message': 'Please enter your M-Pesa PIN on your phone.'
                })
            else:
                return JsonResponse({
                    'success': False, 
                    'error': mpesa_response.get('ResponseDescription', 'M-Pesa request failed')
                })

        except WiFiPackage.DoesNotExist:
            return JsonResponse({'success': False, 'error': 'Package not found'})
        except Exception as e:
            return JsonResponse({'success': False, 'error': str(e)})

    return JsonResponse({'success': False, 'error': 'Invalid request'})


def check_payment_status(request):
    transaction_id = request.GET.get('transaction_id')
    transaction = get_object_or_404(Transaction, id=transaction_id)
    
    # 1. Process simulation (if still pending)
    if transaction.status == 'PENDING':
        time_elapsed = timezone.now() - transaction.created_at
        if time_elapsed.total_seconds() > 5:
            transaction.status = 'SUCCESS'
            transaction.save()
            
            # Create everything needed
            voucher = Voucher.objects.create(package=transaction.package)
            subscriber, _ = Subscriber.objects.get_or_create(mac_address=transaction.phone)
            
            expiry = timezone.now() + datetime.timedelta(hours=transaction.package.duration_hours)
            ActiveSession.objects.create(
                subscriber=subscriber,
                voucher=voucher,
                end_time=expiry,
                is_active=True
            )

    # 2. THE CRITICAL CHECK: Does the session exist yet?
    session_exists = ActiveSession.objects.filter(
        subscriber__mac_address=transaction.phone,
        is_active=True
    ).exists()

    # Only return 'ready: True' if payment is SUCCESS AND session is in DB
    return JsonResponse({
        'ready': transaction.status == 'SUCCESS' and session_exists,
        'transaction_id': transaction.id
    })


# 5. PROCESS EXISTING VOUCHER (For manual entry)

def process_voucher(request):
    if request.method == "POST":
        try:
            data = json.loads(request.body)
            input_code = data.get('voucher_code', '').strip().upper()
            
            # 1. Search for the voucher by code
            voucher = Voucher.objects.filter(code__iexact=input_code).first()
            
            if not voucher:
                return JsonResponse({'success': False, 'message': f'Code "{input_code}" not found.'})

            # 2. Try to find a related transaction
            transaction = Transaction.objects.filter(
                package=voucher.package, 
                status='SUCCESS'
            ).order_by('-created_at').first()
            
            # 3. If no transaction exists (e.g., manual voucher), create a dummy one 
            # so the success page doesn't crash
            if not transaction:
                transaction = Transaction.objects.create(
                    reference=f"MANUAL-{voucher.code}",
                    phone="Manual-User",
                    package=voucher.package,
                    amount=voucher.package.price,
                    status='SUCCESS'
                )

            return JsonResponse({
                'success': True, 
                'transaction_id': transaction.id
            })

        except Exception as e:
            return JsonResponse({'success': False, 'message': str(e)})

    return JsonResponse({'success': False, 'message': 'Invalid Request'})


def success(request, transaction_id):
	# 1. Grab the MAC from the URL parameter
    user_mac = request.GET.get('mac', 'No MAC provided in URL')

    # 2. This prints directly to your VS Code / CMD terminal
    print("\n" + "="*30)
    print(f"DEVICE CONNECTED: {user_mac}")
    print("="*30 + "\n")
	
    transaction = get_object_or_404(Transaction, id=transaction_id)
    
    # Get the session we just created
    session = ActiveSession.objects.filter(
        subscriber__mac_address=transaction.phone, # Or MAC used during check
        is_active=True
    ).last()

    # Calculate precise seconds remaining
    remaining_seconds = 0
    if session:
        delta = session.end_time - timezone.now()
        remaining_seconds = max(0, int(delta.total_seconds()))

    context = {
        'voucher': session.voucher,
        'package': transaction.package,
        'qr_code': session.voucher.generate_qr_code(),
        'remaining_seconds': remaining_seconds,
        'session_id': session.id
    }
    return render(request, 'netgate/success.html', context)