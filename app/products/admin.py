from django.contrib import admin
from .models import Product


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ('name', 'sku', 'category', 'price', 'created_at')
    list_filter = ('category',)
    search_fields = ('name', 'sku')
    ordering = ('name',)
    autocomplete_fields = ('category',)

