from django.contrib.auth import get_user_model
from django.db import transaction
from django.utils import timezone
from rest_framework import generics, permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView

from behaviors.models import UserBehavior
from carts.models import Cart
from payments.models import Payment, PaymentLog
from shipping.models import Shipment, ShippingStatusHistory
from .models import Order, OrderItem, OrderStatusHistory
from .serializers import OrderCreateSerializer, OrderSerializer, OrderStatusUpdateSerializer

User = get_user_model()


class OrderCreateView(APIView):
    permission_classes = [permissions.AllowAny]

    @transaction.atomic
    def post(self, request):
        serializer = OrderCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        user = User.objects.get(pk=data['user_id'])
        cart = Cart.objects.prefetch_related('items__product', 'items__product__inventory').get(user=user)
        if not cart.items.exists():
            return Response({'detail': 'Cart is empty.'}, status=status.HTTP_400_BAD_REQUEST)

        for item in cart.items.all():
            if item.product.inventory.available_quantity < item.quantity:
                return Response(
                    {'detail': f'Product {item.product.name} is out of stock or quantity is not enough.'},
                    status=status.HTTP_400_BAD_REQUEST,
                )

        subtotal = cart.subtotal
        shipping_fee = data['shipping_fee']
        order = Order.objects.create(
            user=user,
            subtotal=subtotal,
            shipping_fee=shipping_fee,
            total=subtotal + shipping_fee,
            payment_method=data['payment_method'],
            shipping_address=data['shipping_address'],
            note=data.get('note', ''),
        )
        OrderStatusHistory.objects.create(order=order, status=order.status, note='Order created from cart.')

        for item in cart.items.all():
            product = item.product
            OrderItem.objects.create(
                order=order,
                product_id=product.id,
                product_name=product.name,
                sku=product.sku,
                price=product.price,
                quantity=item.quantity,
                line_total=item.line_total,
            )
            inventory = product.inventory
            inventory.quantity -= item.quantity
            inventory.save(update_fields=['quantity', 'updated_at'])
            UserBehavior.objects.create(
                user_id=user.id,
                product=product,
                action=UserBehavior.ACTION_PURCHASE,
                timestamp=timezone.now(),
            )

        payment = Payment.objects.create(order=order, method=data['payment_method'], amount=order.total)
        PaymentLog.objects.create(payment=payment, message='Payment transaction created.')
        shipment = Shipment.objects.create(
            order=order,
            shipping_fee=shipping_fee,
            address=data['shipping_address'],
        )
        ShippingStatusHistory.objects.create(shipment=shipment, status=shipment.status, note='Shipment created.')
        cart.items.all().delete()

        return Response(OrderSerializer(order).data, status=status.HTTP_201_CREATED)


class OrderDetailView(generics.RetrieveAPIView):
    queryset = Order.objects.prefetch_related('items', 'status_history')
    serializer_class = OrderSerializer
    permission_classes = [permissions.AllowAny]


class UserOrderListView(generics.ListAPIView):
    serializer_class = OrderSerializer
    permission_classes = [permissions.AllowAny]

    def get_queryset(self):
        return Order.objects.prefetch_related('items', 'status_history').filter(user_id=self.kwargs['user_id'])


class OrderCancelView(APIView):
    permission_classes = [permissions.AllowAny]

    def put(self, _request, pk):
        order = Order.objects.get(pk=pk)
        if order.status in [Order.STATUS_DELIVERED, Order.STATUS_CANCELLED]:
            return Response({'detail': 'Order cannot be cancelled.'}, status=status.HTTP_400_BAD_REQUEST)
        order.status = Order.STATUS_CANCELLED
        order.save(update_fields=['status', 'updated_at'])
        OrderStatusHistory.objects.create(order=order, status=order.status, note='Order cancelled.')
        return Response(OrderSerializer(order).data)


class OrderStatusUpdateView(APIView):
    permission_classes = [permissions.AllowAny]

    def put(self, request, pk):
        serializer = OrderStatusUpdateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        order = Order.objects.get(pk=pk)
        order.status = serializer.validated_data['status']
        order.save(update_fields=['status', 'updated_at'])
        OrderStatusHistory.objects.create(
            order=order,
            status=order.status,
            note=serializer.validated_data.get('note', ''),
        )
        return Response(OrderSerializer(order).data)
