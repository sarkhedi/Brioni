from django.shortcuts import render, redirect
from django.contrib import messages
from django.utils import timezone
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST
from .models import Coupon, CouponUsage
from .forms import CouponApplyForm
from django.db import DatabaseError

@require_POST
@login_required(login_url='login')
def coupon_apply(request):
    now = timezone.now()
    form = CouponApplyForm(request.POST)
    if form.is_valid():
        code = form.cleaned_data['code']
        try:
            coupon = Coupon.objects.get(code__iexact=code, valid_from__lte=now, valid_to__gte=now, active=True)
            try:
                if CouponUsage.objects.filter(user=request.user, coupon=coupon).exists():
                    request.session['coupon_id'] = None
                    messages.error(request, 'You have already used this coupon.')
                else:
                    request.session['coupon_id'] = coupon.id
                    messages.success(request, 'Coupon applied successfully!')
            except DatabaseError:
                request.session['coupon_id'] = None
                messages.error(request, 'You have already used this coupon.')
        except Coupon.DoesNotExist:
            request.session['coupon_id'] = None
            messages.error(request, 'Invalid coupon code.')
    return redirect('cart')
