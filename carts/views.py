from django.contrib.auth import get_user_model
from django.utils import timezone
from rest_framework import permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView

from behaviors.models import UserBehavior
from products.models import Product
from .models import Cart, CartItem
from .serializers import CartSerializer, CartItemSerializer

User = get_user_model()


def get_cart(user_id):
    user = User.objects.get(pk=user_id)
    cart, _ = Cart.objects.get_or_create(user=user)
    return cart


class CartDetailView(APIView):
    permission_classes = [permissions.AllowAny]

    def get(self, _request, user_id):
        return Response(CartSerializer(get_cart(user_id)).data)


class CartItemCreateView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request, user_id):
        cart = get_cart(user_id)
        serializer = CartItemSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        product = Product.objects.select_related('inventory').get(pk=serializer.validated_data['product_id'])
        quantity = serializer.validated_data.get('quantity', 1)
        if product.inventory.available_quantity < quantity:
            return Response({'detail': 'Product is out of stock or quantity is not enough.'}, status=status.HTTP_400_BAD_REQUEST)

        item, created = CartItem.objects.get_or_create(cart=cart, product=product, defaults={'quantity': quantity})
        if not created:
            item.quantity += quantity
            if product.inventory.available_quantity < item.quantity:
                return Response({'detail': 'Product is out of stock or quantity is not enough.'}, status=status.HTTP_400_BAD_REQUEST)
            item.save(update_fields=['quantity', 'updated_at'])

        UserBehavior.objects.create(
            user_id=user_id,
            product=product,
            action=UserBehavior.ACTION_ADD_TO_CART,
            timestamp=timezone.now(),
        )
        return Response(CartSerializer(cart).data, status=status.HTTP_201_CREATED)


class CartItemUpdateView(APIView):
    permission_classes = [permissions.AllowAny]

    def put(self, request, user_id, item_id):
        cart = get_cart(user_id)
        item = cart.items.select_related('product', 'product__inventory').get(pk=item_id)
        quantity = int(request.data.get('quantity', item.quantity))
        if quantity <= 0:
            item.delete()
            return Response(CartSerializer(cart).data)
        if item.product.inventory.available_quantity < quantity:
            return Response({'detail': 'Product is out of stock or quantity is not enough.'}, status=status.HTTP_400_BAD_REQUEST)
        item.quantity = quantity
        item.save(update_fields=['quantity', 'updated_at'])
        return Response(CartSerializer(cart).data)

    def delete(self, _request, user_id, item_id):
        cart = get_cart(user_id)
        item = cart.items.get(pk=item_id)
        UserBehavior.objects.create(
            user_id=user_id,
            product=item.product,
            action=UserBehavior.ACTION_REMOVE_FROM_CART,
            timestamp=timezone.now(),
        )
        item.delete()
        return Response(CartSerializer(cart).data)


class CartClearView(APIView):
    permission_classes = [permissions.AllowAny]

    def delete(self, _request, user_id):
        cart = get_cart(user_id)
        cart.items.all().delete()
        return Response({'detail': 'Cart cleared.'})
