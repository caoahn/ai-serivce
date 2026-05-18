from django.urls import path

from .views import ShipmentByOrderView, ShipmentCreateView, ShipmentStatusUpdateView, ShippingFeeView

urlpatterns = [
    path('create/', ShipmentCreateView.as_view(), name='shipping-create'),
    path('<int:order_id>/', ShipmentByOrderView.as_view(), name='shipping-by-order'),
    path('shipment/<int:pk>/status/', ShipmentStatusUpdateView.as_view(), name='shipping-status-update'),
    path('fee/', ShippingFeeView.as_view(), name='shipping-fee'),
]
