from django.urls import path
from . import views

urlpatterns = [
    path('distributor/login/',              views.distributor_login,    name='distributor_login'),
    path('admin-portal/login/',             views.admin_login,          name='admin_login'),
    path('logout/',                         views.logout_view,          name='logout'),
    path('forgot-password/',               views.forgot_password,      name='forgot_password'),
    path('verify-otp/',                    views.verify_otp_view,      name='verify_otp'),
    path('reset-password/',                views.reset_password,       name='reset_password'),
    path('admin-portal/dashboard/',        views.admin_dashboard,      name='admin_dashboard'),
    path('admin-portal/customers/',        views.admin_customers,      name='admin_customers'),
    path('admin-portal/products/',         views.admin_products,       name='admin_products'),
    path('admin-portal/request-logs/',     views.admin_request_logs,   name='admin_request_logs'),
]
