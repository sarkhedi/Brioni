from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate, update_session_auth_hash
from django.http import HttpResponseForbidden
from django.contrib.auth.forms import AuthenticationForm, PasswordChangeForm
from django.contrib.auth.models import User
from .forms import RegisterForm, UserForm, UserProfileForm, ContactForm
from django.contrib import messages
from apps.orders.models import Order
from .models import UserProfile
from django.contrib.auth.decorators import login_required


def register_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')

    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            try:
                user = form.save()
                # Create UserProfile for the new user
                UserProfile.objects.get_or_create(user=user)
                # Specify the backend for login since we have multiple backends
                login(request, user, backend='django.contrib.auth.backends.ModelBackend')
                messages.success(
                    request, 
                    f"Welcome to Brioni, {user.first_name}! Your account has been created successfully."
                )
                return redirect('dashboard')
            except Exception as e:
                messages.error(request, f"An error occurred during registration. Please try again.")
        else:
            messages.error(request, "Please correct the errors below.")
    else:
        form = RegisterForm()
    return render(request, 'accounts/register.html', {'form': form})


def login_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')

    if request.method == 'POST':

        email = request.POST.get('email') or request.POST.get('username')
        password = request.POST.get('password')

        if not email or '@' not in email:
            messages.error(request, "Please enter a valid Gmail address.")
            return render(request, 'accounts/login.html', {'form': AuthenticationForm()})
        if not email.lower().endswith('@gmail.com'):
            messages.error(request, "Only Gmail addresses are allowed for login.")
            return render(request, 'accounts/login.html', {'form': AuthenticationForm()})
        try:
            user_obj = User.objects.get(email__iexact=email)
        except User.DoesNotExist:
            messages.error(request, "Invalid email or password.")
            return render(request, 'accounts/login.html', {'form': AuthenticationForm()})

        user = authenticate(username=user_obj.username, password=password)

        if user is not None:
            login(request, user)
            messages.info(request, f"You are now logged in.")
            url = request.GET.get('next')
            return redirect(url) if url else redirect('dashboard')
        else:
            messages.error(request, "Invalid email or password.")

    form = AuthenticationForm()
    return render(request, 'accounts/login.html', {'form': form})


def logout_view(request):
    logout(request)
    messages.info(request, "You have successfully logged out.")
    return redirect('login')


@login_required
def dashboard(request):
    from apps.products.models import Wishlist
    from django.db.models import Sum

    orders = Order.objects.order_by('-created_at').filter(user_id=request.user.id, is_ordered=True)
    orders_count = orders.count()


    total_spent = orders.aggregate(Sum('order_total'))['order_total__sum'] or 0


    wishlist_count = Wishlist.objects.filter(user=request.user).count()

    try:
        userprofile = UserProfile.objects.get(user=request.user)
    except UserProfile.DoesNotExist:
        userprofile = None

    context = {
        'orders': orders,
        'orders_count': orders_count,
        'userprofile': userprofile,
        'wishlist_count': wishlist_count,
        'total_spent': total_spent,
    }
    return render(request, 'accounts/dashboard.html', context)


@login_required
def my_orders(request):
    try:
        orders = Order.objects.filter(user=request.user, is_ordered=True).order_by('-created_at')
    except:
        orders = None

    try:
        userprofile = UserProfile.objects.get(user=request.user)
    except UserProfile.DoesNotExist:
        userprofile = None

    context = {
        'orders': orders,
        'userprofile': userprofile
    }
    return render(request, 'accounts/my_orders.html', context)


@login_required
def order_detail(request, order_number):
    try:
        order = Order.objects.get(user=request.user, order_number=order_number, is_ordered=True)
        from apps.orders.models import OrderProduct
        order_products = OrderProduct.objects.filter(order=order)
        subtotal = order.order_total - order.tax

        try:
            userprofile = UserProfile.objects.get(user=request.user)
        except UserProfile.DoesNotExist:
            userprofile = None

        context = {
            'order': order,
            'order_products': order_products,
            'subtotal': subtotal,
            'userprofile': userprofile,
        }
        return render(request, 'accounts/order_detail.html', context)
    except Order.DoesNotExist:
        messages.error(request, 'Order not found.')
        return redirect('my_orders')


@login_required
def order_status_api(request, order_number):
    from django.http import JsonResponse
    try:
        order = Order.objects.get(user=request.user, order_number=order_number, is_ordered=True)
        return JsonResponse({
            'status': order.status,
            'order_number': order.order_number,
            'updated_at': order.updated_at.isoformat()
        })
    except Order.DoesNotExist:
        return JsonResponse({'error': 'Order not found'}, status=404)


@login_required
def edit_profile(request):
    try:
        userprofile = UserProfile.objects.get(user=request.user)
    except UserProfile.DoesNotExist:
        userprofile = UserProfile.objects.create(user=request.user)

    if request.method == 'POST':
        user_form = UserForm(request.POST, instance=request.user)
        profile_form = UserProfileForm(request.POST, request.FILES, instance=userprofile)
        if user_form.is_valid() and profile_form.is_valid():
            user_form.save()
            profile_form.save()
            messages.success(request, 'Your profile has been updated.')
            return redirect('dashboard')
        else:
            messages.error(request, 'Please correct the errors below.')
    else:
        user_form = UserForm(instance=request.user)
        profile_form = UserProfileForm(instance=userprofile)

    context = {
        'user_form': user_form,
        'profile_form': profile_form,
        'userprofile': userprofile,
    }
    return render(request, 'accounts/edit_profile.html', context)


@login_required
def change_password(request):
    if request.method == 'POST':
        form = PasswordChangeForm(request.user, request.POST)
        if form.is_valid():
            user = form.save()
            update_session_auth_hash(request, user)
            messages.success(request, 'Your password was successfully updated!')
            return redirect('dashboard')
        else:
            messages.error(request, 'Please correct the error below.')
    else:
        form = PasswordChangeForm(request.user)

    try:
        userprofile = UserProfile.objects.get(user=request.user)
    except UserProfile.DoesNotExist:
        userprofile = None

    context = {
        'form': form,
        'userprofile': userprofile
    }
    return render(request, 'accounts/change_password.html', context)


def contact(request):
    if request.method == 'POST':
        form = ContactForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Your message has been sent successfully!')
            return redirect('contact')
    else:
        form = ContactForm()
    return render(request, 'pages/contact.html', {'form': form})


def blog(request):
    return render(request, 'blog.html')


@login_required
def manage_users(request):
    if not request.user.is_superuser:
        return HttpResponseForbidden("You do not have permission to access this page.")

    users = User.objects.filter(is_superuser=False, is_staff=False).select_related('userprofile').order_by('-date_joined')

    try:
        userprofile = UserProfile.objects.get(user=request.user)
    except UserProfile.DoesNotExist:
        userprofile = None

    context = {
        'users': users,
        'userprofile': userprofile,
    }
    return render(request, 'accounts/manage_users.html', context)


@login_required
def delete_user(request, user_id):
    if not request.user.is_superuser:
        return HttpResponseForbidden("You do not have permission to perform this action.")

    if request.method == 'POST':
        user_to_delete = get_object_or_404(User, id=user_id)

        # Prevent deleting superusers or staff
        if user_to_delete.is_superuser or user_to_delete.is_staff:
            messages.error(request, "You cannot delete admin or staff users.")
            return redirect('manage_users')

        # Prevent deleting yourself
        if user_to_delete == request.user:
            messages.error(request, "You cannot delete your own account.")
            return redirect('manage_users')

        user_name = user_to_delete.get_full_name() or user_to_delete.username
        user_to_delete.delete()
        messages.success(request, f'User "{user_name}" has been successfully deleted.')

    return redirect('manage_users')
