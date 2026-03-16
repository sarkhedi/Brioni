from django.urls import path
from . import views

urlpatterns = [
    path('place_order/', views.place_order, name='place_order'),
    path('payments/<str:order_number>/', views.payments, name='payments'),
    path('track_order/', views.track_order, name='track_order'),
    path('cancel_order/<str:order_number>/', views.cancel_order, name='cancel_order'),
    path('return_order/<str:order_number>/', views.return_order, name='return_order'),
]