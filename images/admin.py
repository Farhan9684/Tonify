from django.contrib import admin
from .models import ImageJob, Payment

@admin.register(ImageJob)
class ImageJobAdmin(admin.ModelAdmin):
    list_display = ['user', 'style', 'created_at', 'status_display']
    list_filter = ['style', 'created_at']
    search_fields = ['user__username']
    date_hierarchy = 'created_at'

    # Helper to show if the image was processed
    def status_display(self, obj):
        return "✅ Completed" if obj.processed_image else "❌ Pending/Failed"
    status_display.short_description = "Status"

@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    # Added 'is_successful' to the list display
    list_display = ['user', 'amount', 'subscription_type', 'is_successful', 'created_at']
    
    # Added filters for success status
    list_filter = ['subscription_type', 'is_successful', 'created_at']
    
    # Added search by Order ID so you can find specific transactions
    search_fields = ['user__username', 'card_holder', 'razorpay_order_id']