from django.db import models
from django.db.models import Sum


class Warehouse(models.Model):
    name = models.CharField(max_length=150, unique=True)
    location = models.CharField(max_length=255, blank=True)
    capacity = models.PositiveIntegerField(default=0)
    products = models.ManyToManyField(
        'products.Product',
        through='WarehouseInventory',
        related_name='warehouses'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['name']
        verbose_name = 'Warehouse'
        verbose_name_plural = 'Warehouses'

    def __str__(self):
        return self.name

    @property
    def total_products(self):
        return self.inventory_items.aggregate(total=Sum('quantity'))['total'] or 0

    def products_in_stock(self):
        return self.products.filter(warehouseinventory__quantity__gt=0).distinct()

    def product_count(self):
        return self.products_in_stock().count()


class WarehouseInventory(models.Model):
    warehouse = models.ForeignKey(
        Warehouse,
        on_delete=models.CASCADE,
        related_name='inventory_items'
    )
    product = models.ForeignKey(
        'products.Product',
        on_delete=models.CASCADE,
        related_name='inventory_items'
    )
    quantity = models.PositiveIntegerField(default=0)
    last_updated = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ('warehouse', 'product')
        ordering = ['-last_updated']
        verbose_name = 'Warehouse Inventory'
        verbose_name_plural = 'Warehouse Inventories'

    def __str__(self):
        return f"{self.product.name} @ {self.warehouse.name}: {self.quantity}"

