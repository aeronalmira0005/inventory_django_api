from rest_framework import serializers
from .models import Warehouse, WarehouseInventory


class WarehouseSerializer(serializers.ModelSerializer):
    class Meta:
        model = Warehouse
        fields = ['id', 'name', 'location', 'created_at', 'updated_at']
        read_only_fields = ['id', 'created_at', 'updated_at']

class WarehouseInventorySerializer(serializers.ModelSerializer):
    warehouse_name = serializers.CharField(source='warehouse.name', read_only=True)
    product_name = serializers.CharField(source='product.name', read_only=True)

    class Meta:
        model = WarehouseInventory
        fields = ['id', 'warehouse', 'warehouse_name', 'product', 'product_name', 'quantity', 'last_updated']
        read_only_fields = ['id', 'last_updated']

