from django.db import models
from users.models import User

class ImageJob(models.Model):
    STYLE_CHOICES = [
        ('3d', '3D Disney/Pixar'),
        ('2d', '2D Anime'),
        ('anime', 'Ghibli/Anime'),
        ('comic', 'Comic Style'),
        ('pencil', 'Pencil Sketch'),
        ('painting', 'Oil Painting'),
    ]
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='image_jobs')
    style = models.CharField(max_length=20, choices=STYLE_CHOICES)
    original_image = models.ImageField(upload_to='originals/')
    processed_image = models.ImageField(upload_to='processed/', null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.user.username} - {self.get_style_display()} - {self.created_at.strftime('%Y-%m-%d')}"

class Payment(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    subscription_type = models.CharField(max_length=20, default='monthly')
    created_at = models.DateTimeField(auto_now_add=True)
    
    # --- NEW FIELDS TO FIX ERROR ---
    # Made card fields optional (null=True) because UPI/Netbanking don't use them
    card_holder = models.CharField(max_length=100, blank=True, null=True)
    card_last4 = models.CharField(max_length=4, blank=True, null=True)
    
    # Tracking fields
    razorpay_order_id = models.CharField(max_length=100, blank=True, null=True)
    razorpay_payment_id = models.CharField(max_length=100, blank=True, null=True)
    is_successful = models.BooleanField(default=False)
    
    def __str__(self):
        status = "✅" if self.is_successful else "❌"
        return f"{status} {self.user.username} - ₹{self.amount} ({self.created_at.strftime('%Y-%m-%d')})"