from django.urls import path
from . import views

urlpatterns = [
    path('register/',                           views.register,         name='register'),
    path('distributor/dashboard/',              views.dashboard,        name='distributor_dashboard'),
    path('distributor/profile/edit/',           views.profile_edit,     name='profile_edit'),
    # Products
    path('distributor/products/',               views.product_list,     name='product_list'),
    path('distributor/products/add/',           views.product_add,      name='product_add'),
    path('distributor/products/edit/<int:pk>/', views.product_edit,     name='product_edit'),
    path('distributor/products/delete/<int:pk>/', views.product_delete, name='product_delete'),
    # Requests
    path('distributor/requests/',               views.request_list,     name='distributor_requests'),
    path('distributor/requests/<int:request_id>/accept/', views.respond_request, {'action': 'accept'}, name='request_accept'),
    path('distributor/requests/<int:request_id>/deny/',   views.respond_request, {'action': 'deny'},   name='request_deny'),
]
