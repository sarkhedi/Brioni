from django.urls import path
from . import views

urlpatterns = [
    path('', views.cart, name='cart'),
    path('add_cart/<int:product_id>/', views.add_cart, name='add_cart'),
    path('remove_cart/<int:product_id>/', views.remove_cart, name='remove_cart'),
    path('remove_cart_item/<int:product_id>/', views.remove_cart_item, name='remove_cart_item'),
    path('checkout/', views.checkout, name='checkout'),
    # AJAX APIs
    path('api/add/<int:product_id>/', views.add_cart_api, name='add_cart_api'),
    path('api/remove/<int:product_id>/', views.remove_cart_api, name='remove_cart_api'),
    path('api/remove_item/<int:product_id>/', views.remove_cart_item_api, name='remove_cart_item_api'),
]
