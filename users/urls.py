from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import AddressViewSet, LoginView, MeView, RefreshTokenView, RegisterView

router = DefaultRouter()
router.register('addresses', AddressViewSet, basename='addresses')

urlpatterns = [
    path('register/', RegisterView.as_view(), name='register'),
    path('login/', LoginView.as_view(), name='login'),
    path('refresh/', RefreshTokenView.as_view(), name='token-refresh'),
    path('me/', MeView.as_view(), name='me'),
    path('', include(router.urls)),
]
