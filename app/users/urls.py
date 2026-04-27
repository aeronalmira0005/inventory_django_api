from django.urls import path
from .views import RegisterView, TokenObtainPairWithSaveView, TokenRefreshWithSaveView


urlpatterns = [
    path('token/', TokenObtainPairWithSaveView.as_view(), name='login'),
    path('token/refresh/', TokenRefreshWithSaveView.as_view(), name='refresh_token'),
    path('register/', RegisterView.as_view(), name='register_user'),
]