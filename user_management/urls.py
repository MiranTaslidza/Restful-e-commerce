from django.urls import path
from . import views

app_name = 'user_management'

urlpatterns = [
    path('dashboard/', views.dashboard, name='dashboard'),
    path('customers/', views.customers, name='customers'),
    path('customers/<int:pk>/', views.customer_detail, name='customer_detail'),
    path('customers/<int:pk>/block/', views.block_customer, name='block_customer'),
    path('customers/<int:pk>/unblock/', views.unblock_customer, name='unblock_customer'),
]