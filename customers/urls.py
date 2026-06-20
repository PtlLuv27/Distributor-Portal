from django.urls import path
from . import views

urlpatterns = [
    path('',                            views.homepage,           name='homepage'),
    path('customer/register/',          views.customer_register,  name='customer_register'),
    path('customer/login/',             views.customer_login,     name='customer_login'),
    path('customer/dashboard/',         views.customer_dashboard, name='customer_dashboard'),
    path('product/<int:product_id>/request/', views.request_product, name='request_product'),
]
