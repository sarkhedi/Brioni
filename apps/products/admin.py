from django.contrib import admin
from .models import Product, ProductColor, ProductSize, ProductImage, ReviewRating, Wishlist

SIZE_DISABLED_ACCESSORY_SLUGS = ['belts', 'wallets']

SIZE_REQUIRED_CATEGORY_SLUGS = [
    'shirts', 't-shirts', 'polo-t-shirts', 'hoodies', 'sweatshirts',
    'jeans', 'trousers', 'cargo-pants',
    'suits', 'blazers', 'kurta',
    'formal-shoes', 'sneakers', 'shoes',
]


class ProductImageInline(admin.TabularInline):
    model = ProductImage
    extra = 1
    fields = ('image_preview', 'image', 'alt_text', 'sort_order')
    readonly_fields = ('image_preview',)

    def image_preview(self, obj):
        if obj.image:
            from django.utils.html import format_html
            return format_html('<img src="{}" style="width: 100px; height: auto; object-fit: contain;" />', obj.image.url)
        return '-'
    image_preview.short_description = 'Preview'


class ProductColorInline(admin.TabularInline):
    model = ProductColor
    extra = 1
    fields = ('name', 'color_code', 'image', 'stock', 'is_active', 'sort_order')


class ProductSizeInline(admin.TabularInline):
    model = ProductSize
    extra = 1
    fields = ('name', 'stock', 'is_active', 'sort_order')


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ['name', 'category', 'price', 'stock', 'is_size_required', 'is_available', 'updated_at']
    list_filter = ['is_available', 'is_size_required', 'category']
    list_editable = ['price', 'stock', 'is_size_required', 'is_available']
    prepopulated_fields = {'slug': ('name',)}
    inlines = [ProductImageInline, ProductColorInline, ProductSizeInline]

    def save_model(self, request, obj, form, change):
        # Accessories (Watches, Belts, Wallets) → size disabled; Clothing & Footwear → size required
        if obj.category_id:
            slug = obj.category.slug
            if slug in SIZE_DISABLED_ACCESSORY_SLUGS:
                obj.is_size_required = False
            else:
                obj.is_size_required = slug in SIZE_REQUIRED_CATEGORY_SLUGS
        super().save_model(request, obj, form, change)


class ReviewRatingAdmin(admin.ModelAdmin):
    list_display = ['subject', 'rating', 'user', 'product', 'status']
    list_editable = ['status']

admin.site.register(ReviewRating, ReviewRatingAdmin)
admin.site.register(Wishlist)
