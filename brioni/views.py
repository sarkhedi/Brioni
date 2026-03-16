from django.shortcuts import render, redirect
from django.contrib import auth
from django.contrib import messages
from apps.products.models import Product



def home(request):
    products = Product.objects.all().filter(is_available=True)
    allowed_filter_slugs = ['shirts','t-shirts','sweatshirts','jeans','trousers','cargo-pants','suits','blazers']
    name_map = {'shirts':'Shirts','t-shirts':'T-Shirts','sweatshirts':'Sweatshirts','jeans':'Jeans','trousers':'Trousers','cargo-pants':'Cargo Pants','suits':'Suits','blazers':'Blazers'}
    context = {
        'products': products,
        'product_count': products.count(),
        'filter_categories': [{'slug': s, 'category_name': name_map[s]} for s in allowed_filter_slugs],
    }
    return render(request, 'products/product_list.html', context)
    

def product_list(request):
    products = Product.objects.all().filter(is_available=True)
    allowed_filter_slugs = ['shirts','t-shirts','sweatshirts','jeans','trousers','cargo-pants','suits','blazers']
    name_map = {'shirts':'Shirts','t-shirts':'T-Shirts','sweatshirts':'Sweatshirts','jeans':'Jeans','trousers':'Trousers','cargo-pants':'Cargo Pants','suits':'Suits','blazers':'Blazers'}
    context = {
        'products': products,
        'product_count': products.count(),
        'filter_categories': [{'slug': s, 'category_name': name_map[s]} for s in allowed_filter_slugs],
    }
    return render(request, 'products/product_list.html', context)

def new_arrivals(request):
    return render(request, 'products/product_list.html')



def blog(request):
    return render(request, 'pages/blog.html')

def about(request):
    return render(request, 'pages/about.html')

def contact(request):
    return render(request, 'pages/contact.html')

def faq(request):
    return render(request, 'pages/faq.html')





def wishlist(request):
    return render(request, 'products/product_list.html')



def login(request):

    if request.user.is_authenticated:
        return redirect('dashboard')
    return render(request, 'accounts/login.html')

def register(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    return render(request, 'accounts/register.html')

def dashboard(request):
    return redirect('dashboard')


def logout(request):
    auth.logout(request)
    messages.success(request, 'You are logged out.')
    return redirect('home')



def privacy_policy(request):
    return render(request, 'pages/privacy_policy.html')

def terms_conditions(request):
    return render(request, 'pages/terms_conditions.html')
