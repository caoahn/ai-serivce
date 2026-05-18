from django.urls import path

from .views import ConfirmCodView, PaymentCreateView, PaymentDetailView, PaymentWebhookView

urlpatterns = [
    path('create/', PaymentCreateView.as_view(), name='payment-create'),
    path('<int:pk>/', PaymentDetailView.as_view(), name='payment-detail'),
    path('<int:pk>/confirm-cod/', ConfirmCodView.as_view(), name='payment-confirm-cod'),
    path('webhook/', PaymentWebhookView.as_view(), name='payment-webhook'),
]
