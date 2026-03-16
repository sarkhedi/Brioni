from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from django.shortcuts import render
from . import views
from apps.accounts import views as account_views

# Admin branding
admin.site.site_header = "Brioni Admin"
admin.site.site_title = "Brioni Admin"
admin.site.index_title = "Dashboard"

urlpatterns = [

    path('admin/', admin.site.urls),


    path('', views.home, name='home'),
    path('store/', include('apps.products.urls')),


    path('blog/', include('apps.blog.urls')),


    path('contact/', views.contact, name='contact'),
    path('about/', views.about, name='about'),
    path('faq/', views.faq, name='faq'),
    path('privacy-policy/', views.privacy_policy, name='privacy_policy'),
    path('terms-conditions/', views.terms_conditions, name='terms_conditions'),



    path('login/', account_views.login_view, name='login'),
    path('register/', account_views.register_view, name='register'),
    path('logout/', account_views.logout_view, name='logout'),
    path('dashboard/', account_views.dashboard, name='dashboard'),


    path('cart/', include('apps.cart.urls')),





    path('accounts/', include('apps.accounts.urls')),
    
    # Social authentication URLs

    path('orders/', include('apps.orders.urls')),
    path('coupons/', include('apps.coupons.urls', namespace='coupons')),



    path('test-404/', lambda request: render(request, 'pages/404.html')),
]


if settings.DEBUG:
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
