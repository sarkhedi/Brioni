from django.contrib import admin
from .models import Category


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('category_name', 'slug', 'parent')
    search_fields = ('category_name', 'slug')
    list_filter = ('parent',)
    prepopulated_fields = {'slug': ('category_name',)}
