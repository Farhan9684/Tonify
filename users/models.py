# # users/models.py
# from django.contrib.auth.models import AbstractUser
# from django.db import models
# from django.utils import timezone

# class User(AbstractUser):
#     avatar = models.ImageField(upload_to='avatars/', null=True, blank=True)
#     is_premium = models.BooleanField(default=False)
#     images_used = models.IntegerField(default=0)
#     subscription_expires = models.DateTimeField(null=True, blank=True)
#     credits = models.IntegerField(default=5)  # Default 5 free credits
#     last_credit_reset = models.DateTimeField(default=timezone.now)

#     # Fix reverse accessor clash — use unique related_names
#     groups = models.ManyToManyField(
#         'auth.Group',
#         related_name='tonify_users_groups',   # <- unique
#         blank=True,
#         help_text='The groups this user belongs to.',
#         verbose_name='groups',
#     )

#     user_permissions = models.ManyToManyField(
#         'auth.Permission',
#         related_name='tonify_users_permissions',  # <- unique
#         blank=True,
#         help_text='Specific permissions for this user.',
#         verbose_name='user permissions',
#     )

#     def __str__(self):
#         return self.username

#     @property
#     def images_remaining(self):
#         """Calculate remaining free images"""
#         if self.is_premium:
#             return 'Unlimited'
#         return max(0, 4 - self.images_used)











from django.contrib.auth.models import AbstractUser
from django.db import models
from django.utils import timezone

class User(AbstractUser):
    avatar = models.ImageField(upload_to='avatars/', null=True, blank=True)
    
    # --- NEW CREDIT SYSTEM ---
    credits = models.IntegerField(default=5)  # Default 5 free credits
    last_credit_reset = models.DateTimeField(default=timezone.now) # Tracks monthly reset

    # Fix reverse accessor clash — use unique related_names
    groups = models.ManyToManyField(
        'auth.Group',
        related_name='tonify_users_groups',   # <- unique
        blank=True,
        help_text='The groups this user belongs to.',
        verbose_name='groups',
    )

    user_permissions = models.ManyToManyField(
        'auth.Permission',
        related_name='tonify_users_permissions', 
        blank=True,
        help_text='Specific permissions for this user.',
        verbose_name='user permissions',
    )

    def __str__(self):
        return self.username

    @property
    def images_remaining(self):
        """
        Alias for credits to keep templates working if they use {{ user.images_remaining }}
        """
        return self.credits