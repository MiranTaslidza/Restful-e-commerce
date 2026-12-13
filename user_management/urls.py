from django.urls import path
from . import views

app_name = 'user_management'

urlpatterns = [
    path('dashboard/', views.dashboard, name='dashboard'),
    path('customers/', views.customers, name='customers'),
]