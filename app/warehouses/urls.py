from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import WarehouseViewSet, WarehouseInventoryViewSet

inventory_list = WarehouseInventoryViewSet.as_view({
    'get': 'list',
    'post': 'create'
})

inventory_detail = WarehouseInventoryViewSet.as_view({
    'get': 'retrieve',
    'patch': 'partial_update',
    'put': 'update',
    'delete': 'destroy'
})

router = DefaultRouter()
router.register(r'', WarehouseViewSet, basename='warehouse')

urlpatterns = [
    path('', include(router.urls)),
    path('<int:warehouse_id>/inventory/', inventory_list),
    path('<int:warehouse_id>/inventory/<int:pk>/', inventory_detail),
]