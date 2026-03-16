from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator

class Coupon(models.Model):
    DISCOUNT_TYPE = (
        ('Percentage', 'Percentage'),
        ('Flat', 'Flat Amount'),
    )
    code = models.CharField(max_length=50, unique=True)
    valid_from = models.DateTimeField()
    valid_to = models.DateTimeField()
    discount = models.IntegerField(validators=[MinValueValidator(0)], verbose_name="Discount Value")
    discount_type = models.CharField(max_length=20, choices=DISCOUNT_TYPE, default='Percentage')
    min_amount = models.IntegerField(default=0, verbose_name="Minimum Order Amount")
    active = models.BooleanField()

    def __str__(self):
        return self.code


class CouponUsage(models.Model):
    user = models.ForeignKey('auth.User', on_delete=models.CASCADE)
    coupon = models.ForeignKey(Coupon, on_delete=models.CASCADE)
    used_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('user', 'coupon')
