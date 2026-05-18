from rest_framework import serializers

from .models import Order, OrderItem, OrderStatusHistory


class OrderItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = OrderItem
        fields = ['id', 'product_id', 'product_name', 'sku', 'price', 'quantity', 'line_total']


class OrderStatusHistorySerializer(serializers.ModelSerializer):
    class Meta:
        model = OrderStatusHistory
        fields = ['id', 'status', 'note', 'created_at']


class OrderSerializer(serializers.ModelSerializer):
    items = OrderItemSerializer(many=True, read_only=True)
    status_history = OrderStatusHistorySerializer(many=True, read_only=True)

    class Meta:
        model = Order
        fields = [
            'id', 'user_id', 'status', 'subtotal', 'shipping_fee', 'total', 'payment_method',
            'shipping_address', 'note', 'items', 'status_history', 'created_at', 'updated_at'
        ]


class OrderCreateSerializer(serializers.Serializer):
    user_id = serializers.IntegerField()
    payment_method = serializers.ChoiceField(choices=['COD', 'ONLINE'], default='COD')
    shipping_fee = serializers.DecimalField(max_digits=12, decimal_places=2, default=0)
    shipping_address = serializers.JSONField(default=dict)
    note = serializers.CharField(required=False, allow_blank=True)


class OrderStatusUpdateSerializer(serializers.Serializer):
    status = serializers.ChoiceField(choices=[choice[0] for choice in Order.STATUS_CHOICES])
    note = serializers.CharField(required=False, allow_blank=True)
