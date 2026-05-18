from rest_framework import serializers

from .models import Shipment, ShippingStatusHistory


class ShippingStatusHistorySerializer(serializers.ModelSerializer):
    class Meta:
        model = ShippingStatusHistory
        fields = ['id', 'status', 'note', 'created_at']


class ShipmentSerializer(serializers.ModelSerializer):
    status_history = ShippingStatusHistorySerializer(many=True, read_only=True)

    class Meta:
        model = Shipment
        fields = [
            'id', 'order_id', 'status', 'carrier', 'tracking_code', 'shipping_fee',
            'address', 'status_history', 'created_at', 'updated_at'
        ]
