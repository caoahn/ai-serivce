from django.urls import path

from .views import CartClearView, CartDetailView, CartItemCreateView, CartItemUpdateView

urlpatterns = [
    path('<int:user_id>/', CartDetailView.as_view(), name='cart-detail'),
    path('<int:user_id>/items/', CartItemCreateView.as_view(), name='cart-item-create'),
    path('<int:user_id>/items/<int:item_id>/', CartItemUpdateView.as_view(), name='cart-item-update'),
    path('<int:user_id>/clear/', CartClearView.as_view(), name='cart-clear'),
]
