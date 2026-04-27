from django.contrib import admin
from .models import Warehouse, WarehouseInventory


@admin.register(Warehouse)
class WarehouseAdmin(admin.ModelAdmin):
    list_display = ('name', 'location', 'capacity', 'total_products')
    search_fields = ('name', 'location')
    ordering = ('name',)


@admin.register(WarehouseInventory)
class WarehouseInventoryAdmin(admin.ModelAdmin):
    list_display = ('product', 'warehouse', 'quantity', 'last_updated')
    list_filter = ('warehouse', 'product')
    search_fields = ('product__name', 'warehouse__name')
    ordering = ('-last_updated',)

