from django.contrib import admin
from .models import Coupon, CouponUsage

class CouponAdmin(admin.ModelAdmin):
    list_display = ['code', 'discount_type', 'discount', 'min_amount', 'valid_from', 'valid_to', 'active']
    list_filter = ['active', 'discount_type', 'valid_from', 'valid_to']
    search_fields = ['code']

admin.site.register(Coupon, CouponAdmin)
@admin.register(CouponUsage)
class CouponUsageAdmin(admin.ModelAdmin):
    list_display = ['user', 'coupon', 'used_at']
    list_filter = ['coupon']
    search_fields = ['user__username', 'coupon__code']
