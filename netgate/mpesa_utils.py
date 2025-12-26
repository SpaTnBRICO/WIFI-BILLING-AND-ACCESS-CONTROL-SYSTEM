import requests
from requests.auth import HTTPBasicAuth
from django.conf import settings
from datetime import datetime
import base64

def get_access_token():
    consumer_key = "YOUR_CONSUMER_KEY"
    consumer_secret = "YOUR_CONSUMER_SECRET"
    api_URL = "https://sandbox.safaricom.co.ke/oauth/v1/generate?grant_type=client_credentials"
    
    r = requests.get(api_URL, auth=HTTPBasicAuth(consumer_key, consumer_secret))
    return r.json()['access_token']

def lipa_na_mpesa_push(phone, amount, reference):
    access_token = get_access_token()
    api_url = "https://sandbox.safaricom.co.ke/mpesa/stkpush/v1/processrequest"
    headers = {"Authorization": f"Bearer {access_token}"}
    
    timestamp = datetime.now().strftime('%Y%m%d%H%M%S')
    shortcode = "174379" # Test Paybill
    passkey = "bfb279f9aa9bdbcf158e97dd71a467cd2e0c893059b10f78e6b72ada1ed2c919"
    password = base64.b64encode((shortcode + passkey + timestamp).encode()).decode()

    payload = {
        "BusinessShortCode": shortcode,
        "Password": password,
        "Timestamp": timestamp,
        "TransactionType": "CustomerPayBillOnline",
        "Amount": amount,
        "PartyA": phone, # e.g. 254712345678
        "PartyB": shortcode,
        "PhoneNumber": phone,
        "CallBackURL": "https://your-domain.com/mpesa-callback/",
        "AccountReference": reference,
        "TransactionDesc": "WiFi Payment"
    }
    
    response = requests.post(api_url, json=payload, headers=headers)
    return response.json()


