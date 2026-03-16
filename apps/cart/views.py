from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from apps.products.models import Product, ProductColor
from .models import Cart, CartItem
from django.core.exceptions import ObjectDoesNotExist
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST
from apps.coupons.models import Coupon
from apps.coupons.forms import CouponApplyForm
from decimal import Decimal
from django.http import JsonResponse

def _cart_id(request):
    cart = request.session.session_key
    if not cart:
        cart = request.session.create()
    return cart

def add_cart(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    try:
        cart = Cart.objects.get(cart_id=_cart_id(request))
    except Cart.DoesNotExist:
        cart = Cart.objects.create(cart_id=_cart_id(request))
    cart.save()

    if request.method == 'POST':
        # Color selection (required if product has color variants)
        color_id = request.POST.get('color_id')
        color = None
        has_colors = product.colors.filter(is_active=True).exists()
        if has_colors:
            try:
                color = ProductColor.objects.get(id=color_id, product=product, is_active=True)
            except ProductColor.DoesNotExist:
                messages.error(request, 'Please select a color.')
                return redirect(request.META.get('HTTP_REFERER', 'product_list'))
            if color.stock <= 0:
                messages.error(request, 'Selected color is out of stock.')
                return redirect(request.META.get('HTTP_REFERER', 'product_list'))

        # Store size only when product requires it; otherwise None
        size = (request.POST.get('size') or '').strip() or None
        if product.is_size_required and not size:
            messages.error(request, 'Please select a size.')
            return redirect(request.META.get('HTTP_REFERER', 'product_list'))

        try:
            cart_item = CartItem.objects.get(product=product, cart=cart, size=size, color=color)
            cart_item.quantity += 1
            cart_item.save()
        except CartItem.DoesNotExist:
            cart_item = CartItem.objects.create(
                product=product,
                quantity=1,
                cart=cart,
                size=size,
                color=color
            )
            cart_item.save()
    else:
        # GET: handle quick add from listings or increment in cart
        size = request.GET.get('size')
        color_id = request.GET.get('color_id')
        color = None
        if color_id:
            try:
                color = ProductColor.objects.get(id=color_id, product=product)
            except ProductColor.DoesNotExist:
                color = None
        size = (size or '').strip() or None
        try:
            cart_item = CartItem.objects.get(product=product, cart=cart, size=size, color=color)
            cart_item.quantity += 1
            cart_item.save()
        except CartItem.DoesNotExist:
            # If product does NOT require size and has no active colors, create a new cart item
            has_colors = product.colors.filter(is_active=True).exists()
            if not product.is_size_required and not has_colors:
                CartItem.objects.create(product=product, quantity=1, cart=cart, size=None, color=None)
            else:
                # Redirect to product detail to choose options
                messages.info(request, 'Please select options before adding to bag.')
                return redirect(product.get_url())

    return redirect('cart')

def _cart_totals(request):
    total = 0
    quantity = 0
    try:
        cart = Cart.objects.get(cart_id=_cart_id(request))
        cart_items = CartItem.objects.filter(cart=cart, is_active=True)
        for cart_item in cart_items:
            total += (cart_item.product.price * cart_item.quantity)
            quantity += cart_item.quantity
    except ObjectDoesNotExist:
        cart_items = []
    coupon_id = request.session.get('coupon_id')
    discount = Decimal(0)
    if coupon_id:
        try:
            coupon = Coupon.objects.get(id=coupon_id)
            discount = (Decimal(coupon.discount) / Decimal(100)) * Decimal(total)
        except Coupon.DoesNotExist:
            request.session['coupon_id'] = None
    grand_total = Decimal(total) - discount
    return total, quantity, float(discount), float(grand_total)

def add_cart_api(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    try:
        cart = Cart.objects.get(cart_id=_cart_id(request))
    except Cart.DoesNotExist:
        cart = Cart.objects.create(cart_id=_cart_id(request))
    cart.save()

    size = request.GET.get('size')
    color_id = request.GET.get('color_id')
    color = None
    if color_id:
        try:
            color = ProductColor.objects.get(id=color_id, product=product)
        except ProductColor.DoesNotExist:
            color = None
    size = (size or '').strip() or None
    try:
        cart_item = CartItem.objects.get(product=product, cart=cart, size=size, color=color)
        cart_item.quantity += 1
        cart_item.save()
    except CartItem.DoesNotExist:
        has_colors = product.colors.filter(is_active=True).exists()
        if not product.is_size_required and not has_colors:
            cart_item = CartItem.objects.create(product=product, quantity=1, cart=cart, size=None, color=None)
        else:
            return JsonResponse({'error': 'options_required'}, status=400)
    total, quantity, discount, grand_total = _cart_totals(request)
    return JsonResponse({
        'quantity': cart_item.quantity,
        'item_sub_total': float(cart_item.product.price * cart_item.quantity),
        'total': float(total),
        'discount': float(discount),
        'grand_total': float(grand_total),
    })

def remove_cart_api(request, product_id):
    cart = Cart.objects.get(cart_id=_cart_id(request))
    product = get_object_or_404(Product, id=product_id)
    size = request.GET.get('size') or request.POST.get('size')
    color_id = request.GET.get('color_id') or request.POST.get('color_id')
    color = None
    if color_id:
        try:
            color = ProductColor.objects.get(id=color_id, product=product)
        except ProductColor.DoesNotExist:
            color = None
    size = (size or '').strip() or None
    try:
        cart_item = CartItem.objects.get(product=product, cart=cart, size=size, color=color)
        if cart_item.quantity > 1:
            cart_item.quantity -= 1
            cart_item.save()
        else:
            cart_item.delete()
            cart_item = None
    except CartItem.DoesNotExist:
        cart_item = None
    total, quantity, discount, grand_total = _cart_totals(request)
    return JsonResponse({
        'quantity': cart_item.quantity if cart_item else 0,
        'item_sub_total': float((cart_item.product.price * cart_item.quantity) if cart_item else 0),
        'total': float(total),
        'discount': float(discount),
        'grand_total': float(grand_total),
        'removed': cart_item is None,
    })

def remove_cart_item_api(request, product_id):
    cart = Cart.objects.get(cart_id=_cart_id(request))
    product = get_object_or_404(Product, id=product_id)
    size = request.GET.get('size') or request.POST.get('size')
    color_id = request.GET.get('color_id') or request.POST.get('color_id')
    color = None
    if color_id:
        try:
            color = ProductColor.objects.get(id=color_id, product=product)
        except ProductColor.DoesNotExist:
            color = None
    size = (size or '').strip() or None
    try:
        cart_item = CartItem.objects.get(product=product, cart=cart, size=size, color=color)
        cart_item.delete()
    except CartItem.DoesNotExist:
        pass
    total, quantity, discount, grand_total = _cart_totals(request)
    return JsonResponse({
        'quantity': 0,
        'item_sub_total': 0,
        'total': float(total),
        'discount': float(discount),
        'grand_total': float(grand_total),
        'removed': True,
    })

def remove_cart(request, product_id):
    cart = Cart.objects.get(cart_id=_cart_id(request))
    product = get_object_or_404(Product, id=product_id)
    size = request.GET.get('size') or request.POST.get('size')
    color_id = request.GET.get('color_id') or request.POST.get('color_id')
    color = None
    if color_id:
        try:
            color = ProductColor.objects.get(id=color_id, product=product)
        except ProductColor.DoesNotExist:
            color = None
    size = (size or '').strip() or None
    cart_item = CartItem.objects.get(product=product, cart=cart, size=size, color=color)
    if cart_item.quantity > 1:
        cart_item.quantity -= 1
        cart_item.save()
    else:
        cart_item.delete()
    return redirect('cart')

def remove_cart_item(request, product_id):
    cart = Cart.objects.get(cart_id=_cart_id(request))
    product = get_object_or_404(Product, id=product_id)
    size = request.GET.get('size') or request.POST.get('size')
    color_id = request.GET.get('color_id') or request.POST.get('color_id')
    color = None
    if color_id:
        try:
            color = ProductColor.objects.get(id=color_id, product=product)
        except ProductColor.DoesNotExist:
            color = None
    size = (size or '').strip() or None
    cart_item = CartItem.objects.get(product=product, cart=cart, size=size, color=color)
    cart_item.delete()
    return redirect('cart')

def cart(request, total=0, quantity=0, cart_items=None):
    try:
        cart = Cart.objects.get(cart_id=_cart_id(request))
        cart_items = CartItem.objects.filter(cart=cart, is_active=True)
        for cart_item in cart_items:
            total += (cart_item.product.price * cart_item.quantity)
            quantity += cart_item.quantity
    except ObjectDoesNotExist:
        pass


    coupon_id = request.session.get('coupon_id')
    coupon = None
    discount = 0
    if coupon_id:
        try:
            coupon = Coupon.objects.get(id=coupon_id)

            discount = (Decimal(coupon.discount) / Decimal(100)) * total
        except Coupon.DoesNotExist:
            request.session['coupon_id'] = None

    coupon_apply_form = CouponApplyForm()

    context = {
        'total': total,
        'quantity': quantity,
        'cart_items': cart_items,
        'discount': discount,
        'grand_total': total - discount,
        'coupon_apply_form': coupon_apply_form,
        'coupon': coupon,
    }
    return render(request, 'cart/cart.html', context)


@login_required(login_url='login')
def checkout(request, total=0, quantity=0, cart_items=None):
    try:
        cart = Cart.objects.get(cart_id=_cart_id(request))
        cart_items = CartItem.objects.filter(cart=cart, is_active=True)
        for cart_item in cart_items:
            total += (cart_item.product.price * cart_item.quantity)
            quantity += cart_item.quantity
    except ObjectDoesNotExist:
        pass


    coupon_id = request.session.get('coupon_id')
    discount = 0
    if coupon_id:
        try:
            coupon = Coupon.objects.get(id=coupon_id)

            discount = (Decimal(coupon.discount) / Decimal(100)) * total
        except Coupon.DoesNotExist:
            request.session['coupon_id'] = None


    context = {
        'total': total,
        'quantity': quantity,
        'cart_items': cart_items,
        'discount': discount,
        'grand_total': total - discount,
    }
    return render(request, 'cart/checkout.html', context)
