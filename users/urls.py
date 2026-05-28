from django.urls import path
from .views import register_new, onboard_new, registration_success

app_name = 'users'

urlpatterns = [
    path('register/', register_new, name='register'),
    path('onboard/<uuid:token>/', onboard_new, name='onboard'),
    path('success/', registration_success, name='registration_success')
]