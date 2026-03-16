from django.contrib import admin
from .models import Banner

class BannerAdmin(admin.ModelAdmin):
    list_display = ('title', 'position', 'is_active', 'updated_at')
    list_editable = ('is_active',)

admin.site.register(Banner, BannerAdmin)
