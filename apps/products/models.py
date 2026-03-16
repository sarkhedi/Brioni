from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone
from datetime import timedelta
from apps.category.models import Category

class Product(models.Model):
    category = models.ForeignKey(Category, related_name='products', on_delete=models.CASCADE)
    name = models.CharField(max_length=200)
    slug = models.SlugField(unique=True)
    description = models.TextField(blank=True)
    mrp = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True, verbose_name="MRP")
    price = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="Selling Price")
    stock = models.PositiveIntegerField(default=0)
    image = models.ImageField(upload_to='products/', blank=True, null=True)
    is_size_required = models.BooleanField(default=False, verbose_name='Size Required')
    is_available = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    @property
    def get_final_price(self):
        """Returns the actual price to be paid by the customer."""
        if self.price and self.price > 0:
            return self.price
        if self.mrp and self.mrp > 0:
            return self.mrp
        return 0

    def get_discount_percentage(self):
        """Calculates the discount percentage relative to MRP."""
        try:
            if not self.mrp or self.mrp <= 0:
                return 0
            
            # If price is missing or same as MRP, no discount
            effective_price = self.get_final_price
            if not effective_price or effective_price >= self.mrp:
                return 0
                
            discount = ((self.mrp - effective_price) / self.mrp) * 100
            return int(round(discount))
        except Exception:
            return 0

    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.name

    def get_url(self):
        from django.urls import reverse
        return reverse('product_detail', args=[self.category.slug, self.slug])


    def is_new(self):
        now = timezone.now()
        return self.created_at >= now - timedelta(days=1)

class ProductColor(models.Model):
    product = models.ForeignKey(Product, related_name='colors', on_delete=models.CASCADE)
    name = models.CharField(max_length=50)
    color_code = models.CharField(max_length=7, blank=True, help_text="Hex code like #A0522D")
    image = models.ImageField(upload_to='products/colors/', blank=True, null=True)
    stock = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)
    sort_order = models.PositiveIntegerField(default=0)

    class Meta:
        unique_together = ('product', 'name')
        ordering = ['sort_order', 'id']

    def __str__(self):
        return f"{self.product.name} - {self.name}"

    @property
    def in_stock(self):
        return self.stock > 0 and self.is_active

    def save(self, *args, **kwargs):
        if not (self.color_code or '').strip():
            name = (self.name or '').strip().lower()
            name_to_hex = {
                'black': '#000000',
                'white': '#ffffff',
                'red': '#ff0000',
                'blue': '#0000ff',
                'green': '#008000',
                'grey': '#808080',
                'gray': '#808080',
                'brown': '#8b4513',
                'beige': '#f5f5dc',
                'navy': '#000080',
                'maroon': '#800000',
                'yellow': '#ffff00',
                'orange': '#ffa500',
                'purple': '#800080',
                'pink': '#ffc0cb',
            }
            if name in name_to_hex:
                self.color_code = name_to_hex[name]
        super().save(*args, **kwargs)


class ProductSize(models.Model):
    product = models.ForeignKey(Product, related_name='sizes', on_delete=models.CASCADE)
    name = models.CharField(max_length=20, help_text="Size like S, M, L, XL, 32, 34, etc.")
    stock = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)
    sort_order = models.PositiveIntegerField(default=0)

    class Meta:
        unique_together = ('product', 'name')
        ordering = ['sort_order', 'id']

    def __str__(self):
        return f"{self.product.name} - {self.name}"

    @property
    def in_stock(self):
        return self.stock > 0 and self.is_active

class ReviewRating(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    subject = models.CharField(max_length=100, blank=True)
    review = models.TextField(max_length=500, blank=True)
    rating = models.FloatField()
    ip = models.CharField(max_length=20, blank=True)
    status = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.subject

class ProductImage(models.Model):
    product = models.ForeignKey(Product, related_name='images', on_delete=models.CASCADE)
    image = models.ImageField(upload_to='products/gallery/')
    alt_text = models.CharField(max_length=200, blank=True, help_text="Optional description for accessibility")
    sort_order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['sort_order', 'id']

    def __str__(self):
        return f"{self.product.name} - Image {self.id}"


class Wishlist(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} - {self.product.name}"
