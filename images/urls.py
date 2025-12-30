# image/urls.py
from django.urls import path
from . import views

urlpatterns = [
    path('', views.landing_view, name='landing'),
    path('app/', views.home_view, name='home'),
    path('process_image/', views.process_image_view, name='process_image'),
    path('history/', views.history_view, name='history'),
    path('payment/', views.payment_view, name='payment'),
    path('api/mock_payment/', views.mock_payment_success, name='mock_payment'),
    path('payment/checkout/', views.checkout_view, name='checkout'),
]