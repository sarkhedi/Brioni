from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import HttpResponse
from .forms import OrderForm
from .models import Order, OrderProduct, Payment
from apps.cart.models import CartItem, Cart
from apps.products.models import Product, ProductColor
from datetime import datetime
from apps.coupons.models import Coupon, CouponUsage
from django.db import DatabaseError


def _cart_id(request):
    cart = request.session.session_key
    if not cart:
        cart = request.session.create()
    return cart

def place_order(request, total=0, quantity=0):
    current_user = request.user

    cart_items = CartItem.objects.filter(cart__cart_id=_cart_id(request))
    cart_count = cart_items.count()
    if cart_count <= 0:
        return redirect('product_list')

    grand_total = 0
    tax = 0
    for cart_item in cart_items:
        total += (cart_item.product.price * cart_item.quantity)
        quantity += cart_item.quantity
    tax = (2 * total) / 100
    grand_total = total + tax

    if request.method == 'POST':
        form = OrderForm(request.POST)
        if form.is_valid():
            data = Order()
            data.user = current_user
            data.first_name = form.cleaned_data['first_name']
            data.last_name = form.cleaned_data['last_name']
            data.phone = form.cleaned_data['phone']
            data.email = form.cleaned_data['email']
            data.address_line_1 = form.cleaned_data['address_line_1']
            data.address_line_2 = form.cleaned_data['address_line_2']
            data.country = form.cleaned_data['country']
            data.state = form.cleaned_data['state']
            data.city = form.cleaned_data['city']
            data.order_note = form.cleaned_data['order_note']
            data.order_total = grand_total
            data.tax = tax
            data.ip = request.META.get('REMOTE_ADDR')
            data.save()


            yr = int(datetime.today().strftime('%Y'))
            dt = int(datetime.today().strftime('%d'))
            mt = int(datetime.today().strftime('%m'))
            d = datetime(yr, mt, dt)
            current_date = d.strftime("%Y%m%d")
            order_number = current_date + str(data.id)
            data.order_number = order_number
            data.save()

            order = Order.objects.get(user=current_user, is_ordered=False, order_number=order_number)
            context = {
                'order': order,
                'cart_items': cart_items,
                'total': total,
                'tax': tax,
                'grand_total': grand_total,
            }
            return render(request, 'orders/payment.html', context)
    return redirect('checkout')


def payments(request, order_number):
    try:
        order = Order.objects.get(user=request.user, is_ordered=False, order_number=order_number)


        payment = Payment(
            user = request.user,
            payment_id = order_number + "PID",
            payment_method = "UPI/Card",
            amount_paid = order.order_total,
            status = "Completed",
        )
        payment.save()


        order.payment = payment
        order.is_ordered = True
        order.save()

        coupon_id = request.session.get('coupon_id')
        if coupon_id:
            try:
                coupon = Coupon.objects.get(id=coupon_id)
                try:
                    CouponUsage.objects.get_or_create(user=request.user, coupon=coupon)
                except DatabaseError:
                    pass
            except Coupon.DoesNotExist:
                pass
            request.session['coupon_id'] = None


        cart_items = CartItem.objects.filter(cart__cart_id=_cart_id(request))

        for item in cart_items:
            orderproduct = OrderProduct()
            orderproduct.order_id = order.id
            orderproduct.payment = payment
            orderproduct.user_id = request.user.id
            orderproduct.product_id = item.product_id
            orderproduct.product_color = item.color
            orderproduct.quantity = item.quantity
            orderproduct.product_price = item.product.price
            orderproduct.size = item.size
            orderproduct.ordered = True
            orderproduct.save()


            # Decrement stock: prefer product color variant if present; otherwise product stock
            if item.color_id:
                try:
                    color_variant = ProductColor.objects.get(id=item.color_id, product_id=item.product_id)
                    if color_variant.stock >= item.quantity:
                        color_variant.stock -= item.quantity
                        color_variant.save()
                except ProductColor.DoesNotExist:
                    pass
            else:
                product = Product.objects.get(id=item.product_id)
                if product.stock >= item.quantity:
                    product.stock -= item.quantity
                    product.save()


        CartItem.objects.filter(cart__cart_id=_cart_id(request)).delete()


        ordered_products = OrderProduct.objects.filter(order_id=order.id)

        context = {
            'order': order,
            'ordered_products': ordered_products,
            'payment': payment,
        }
        return render(request, 'orders/order_complete.html', context)

    except Exception as e:

        print(f"Error: {e}")
        return redirect('product_list')

def track_order(request):
    if request.method == 'POST':
        order_number = request.POST.get('order_number')
        try:
            order = Order.objects.get(order_number=order_number)
            order_products = OrderProduct.objects.filter(order=order)
            context = {
                'order': order,
                'order_products': order_products,
            }
            return render(request, 'orders/track_order.html', context)
        except Order.DoesNotExist:
            context = {
                'error': 'Order not found. Please check your order number.'
            }
            return render(request, 'orders/track_order.html', context)

    return render(request, 'orders/track_order.html')

@login_required
def cancel_order(request, order_number):
    try:
        order = Order.objects.get(order_number=order_number, user=request.user)
        if order.is_cancellable():
            order.status = 'Cancelled'
            order.save()
            messages.success(request, 'Order cancelled successfully.')
        else:
            messages.error(request, 'Order can only be cancelled within 24 hours of placement and before it is processed.')
    except Order.DoesNotExist:
        messages.error(request, 'Order not found.')
    return redirect('order_detail', order_number=order_number)

@login_required
def return_order(request, order_number):
    try:
        order = Order.objects.get(order_number=order_number, user=request.user)
        if order.is_returnable():
            order.status = 'Return Requested'
            order.save()
            messages.success(request, 'Return request submitted successfully.')
        else:
            messages.error(request, 'This order is not eligible for return.')
    except Order.DoesNotExist:
        messages.error(request, 'Order not found.')
    return redirect('order_detail', order_number=order_number)
