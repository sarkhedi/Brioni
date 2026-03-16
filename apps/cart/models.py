from django.db import models
from apps.products.models import Product, ProductColor

class Cart(models.Model):
    cart_id = models.CharField(max_length=250, blank=True)
    date_added = models.DateField(auto_now_add=True)

    def __str__(self):
        return self.cart_id

class CartItem(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    cart = models.ForeignKey(Cart, on_delete=models.CASCADE)
    quantity = models.IntegerField()
    color = models.ForeignKey(ProductColor, on_delete=models.SET_NULL, null=True, blank=True)
    size = models.CharField(max_length=20, null=True, blank=True)
    is_active = models.BooleanField(default=True)

    def sub_total(self):
        return self.product.price * self.quantity

    def __str__(self):
        suffix = f" - {self.color.name}" if self.color_id else ""
        return f"{self.product}{suffix}"
