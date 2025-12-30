# from django.contrib import admin
# from django.contrib.auth.admin import UserAdmin
# from .models import User

# @admin.register(User)
# class CustomUserAdmin(UserAdmin):
#     list_display = ['username', 'email', 'is_premium', 'images_used','credits', 'date_joined']
#     list_filter = ['is_premium', 'is_staff', 'is_active']
#     search_fields = ['username', 'email']
    
#     fieldsets = UserAdmin.fieldsets + (
#         ('Tonify Info', {'fields': ('avatar', 'is_premium', 'images_used', 'subscription_expires')}),
#     )



from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User

@admin.register(User)
class CustomUserAdmin(UserAdmin):
    # Display credits in the user list
    list_display = ['username', 'email', 'credits', 'last_credit_reset', 'date_joined', 'is_staff']
    
    # Filter by staff status or active status
    list_filter = ['is_staff', 'is_active', 'date_joined']
    
    search_fields = ['username', 'email']
    
    # Add a section to the "Edit User" page for credits & avatar
    fieldsets = UserAdmin.fieldsets + (
        ('Tonify Info', {'fields': ('avatar', 'credits', 'last_credit_reset')}),
    )