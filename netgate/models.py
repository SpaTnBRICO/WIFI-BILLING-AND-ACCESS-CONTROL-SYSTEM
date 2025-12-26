import uuid
import datetime
from django.db import models
from django.utils import timezone
import string
import random
import qrcode
import io
import base64

# Create your models here.
class WiFiPackage(models.Model):
    """Defines the available plans (e.g., Lite, Family, Work)."""
    name = models.CharField(max_length=50)
    price = models.DecimalField(max_digits=10, decimal_places=2, help_text="Price in Kenyan Shillings")
    duration_hours = models.PositiveIntegerField(help_text="Time allowed in hours")
    device_limit = models.PositiveIntegerField(default=1, help_text="Number of devices allowed at once")
    data_limit_mb = models.PositiveIntegerField(default=0, help_text="Data limit in MB")
    speed_limit_mbps = models.IntegerField(default=5)

    def __str__(self):
        return f"{self.name} ({self.device_limit} Devices)"

class Subscriber(models.Model):
    """Tracks unique devices by their MAC address."""
    phone_number = models.CharField(max_length=15, blank=True, null=True)
    mac_address = models.CharField(max_length=17, unique=True) # The primary hardware ID
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.mac_address


def generate_custom_voucher(length=8):
    """
    Generates a mixed-case alphanumeric code.
    Example output: 'aB7k9X'
    """
    # Includes abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789
    characters = string.ascii_letters + string.digits
    return ''.join(random.choices(characters, k=length))

class Voucher(models.Model):
    # Set max_length to something high to allow for "infinite" feel
    code = models.CharField(max_length=100, unique=True, editable=False)
    package = models.ForeignKey(WiFiPackage, on_delete=models.CASCADE)
    
    is_active = models.BooleanField(default=True, help_text="False if the voucher itself is expired")
    created_at = models.DateTimeField(auto_now_add=True)
    
    # Track activation window (Shared Clock Logic)
    first_activated_at = models.DateTimeField(null=True, blank=True)

    def save(self, *args, **kwargs):
        if not self.code:
            # You can decide the length here. 
            # For example: 8, 12, or even a random length between 6 and 10
            chosen_length = 10 
            
            new_code = generate_custom_voucher(length=chosen_length)
            while Voucher.objects.filter(code=new_code).exists():
                new_code = generate_custom_voucher(length=chosen_length)
            self.code = new_code
            
        super().save(*args, **kwargs)

    def generate_qr_code(self):
        """Generates a Base64 encoded QR code image of the voucher code."""
        qr = qrcode.QRCode(
            version=1,
            error_correction=qrcode.constants.ERROR_CORRECT_L,
            box_size=10,
            border=4,
        )
        # You can just put the code, or a full login URL
        qr.add_data(self.code)
        qr.make(fit=True)

        img = qr.make_image(fill_color="black", back_color="white")
        
        # Save image to a bytes buffer
        buffer = io.BytesIO()
        img.save(buffer, format="PNG")
        
        # Convert bytes to base64 string
        img_str = base64.b64encode(buffer.getvalue()).decode()
        return f"data:image/png;base64,{img_str}"

class ActiveSession(models.Model):
    """Tracks which specific MAC address is using which Voucher."""
    subscriber = models.ForeignKey(Subscriber, on_delete=models.CASCADE)
    voucher = models.ForeignKey(Voucher, on_delete=models.CASCADE, related_name='sessions')
    start_time = models.DateTimeField(auto_now_add=True)
    end_time = models.DateTimeField()
    is_active = models.BooleanField(default=True)

    download_bytes = models.BigIntegerField(default=0)
    upload_bytes = models.BigIntegerField(default=0)
    
    # Stores the session key or IP from the router if needed
    session_id = models.CharField(max_length=100, null=True, blank=True) 


    @property
    def total_data_used_mb(self):
        """Calculates usage for the Admin display."""
        total = (self.download_bytes + self.upload_bytes) / (1024 * 1024)
        return round(total, 2)

    def save(self, *args, **kwargs):
        """
        Enforce Device Limit Logic: 
        If this is a new active session, check if we need to kick the oldest device.
        """
        if self.is_active and not self.pk:
            limit = self.voucher.package.device_limit
            current_sessions = ActiveSession.objects.filter(
                voucher=self.voucher, 
                is_active=True
            ).order_by('start_time')

            if current_sessions.count() >= limit:
                # Kick the oldest session (FIFO)
                oldest = current_sessions.first()
                oldest.is_active = False
                oldest.save()
                # Note: Here you'd trigger the router to disconnect oldest.subscriber.mac_address
        
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.subscriber.mac_address} on {self.voucher.code}"

class Transaction(models.Model):
    """Audit trail for all payments."""
    STATUS_CHOICES = [('PENDING', 'Pending'), ('SUCCESS', 'Success'), ('FAILED', 'Failed')]
    
    reference = models.CharField(max_length=100, unique=True) # M-Pesa/Stripe ID
    phone = models.CharField(max_length=15)
    package = models.ForeignKey(WiFiPackage, on_delete=models.PROTECT)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='PENDING')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.reference} - {self.status}"