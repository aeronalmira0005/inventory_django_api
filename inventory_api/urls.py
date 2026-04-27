from django.contrib import admin
from .views import home

from django.urls import path, include
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView

urlpatterns = [

    path('', home, name='home'),

    path('admin/', admin.site.urls),

    # JWT
    path('api/token/', TokenObtainPairView.as_view()),
    path('api/token/refresh/', TokenRefreshView.as_view()),

    # Apps
    path('api/users/', include("app.users.urls")),
    path('api/products/', include("app.products.urls")),
    path('api/categories/', include("app.categories.urls")),
    path('api/warehouses/', include("app.warehouses.urls")),
]