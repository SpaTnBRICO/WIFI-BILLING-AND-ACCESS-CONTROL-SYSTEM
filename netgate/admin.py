from django.contrib import admin
from .models import WiFiPackage, Subscriber, Voucher, ActiveSession, Transaction

@admin.register(WiFiPackage)
class WiFiPackageAdmin(admin.ModelAdmin):
    list_display = ('name', 'price', 'duration_hours', 'device_limit', 'data_limit_mb')
    list_editable = ('price', 'device_limit') # Change prices directly from the list

@admin.register(Subscriber)
class SubscriberAdmin(admin.ModelAdmin):
    list_display = ('mac_address', 'phone_number', 'created_at')
    search_fields = ('mac_address', 'phone_number')

@admin.register(Voucher)
class VoucherAdmin(admin.ModelAdmin):
    list_display = ('code', 'package', 'is_active', 'first_activated_at')
    list_filter = ('package', 'is_active')
    search_fields = ('code',)
    readonly_fields = ('code',) # Prevent editing generated codes

@admin.register(ActiveSession)
class ActiveSessionAdmin(admin.ModelAdmin):
    list_display = ('subscriber', 'voucher', 'is_active', 'start_time', 'end_time', 'data_usage_display')
    list_filter = ('is_active',)
    search_fields = ('subscriber__mac_address', 'voucher__code')
    actions = ['force_logout']

    # Display data usage nicely in the list
    def data_usage_display(self, obj):
        return f"{obj.total_data_used_mb:.2f} MB"
    data_usage_display.short_description = "Data Used"

    # Custom Action to disconnect users manually
    @admin.action(description="Force Logout selected devices")
    def force_logout(self, request, queryset):
        queryset.update(is_active=False)
        self.message_user(request, "Selected devices have been deactivated.")

@admin.register(Transaction)
class TransactionAdmin(admin.ModelAdmin):
    list_display = ('reference', 'phone', 'package', 'amount', 'status', 'created_at')
    list_filter = ('status', 'package')