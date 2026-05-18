from rest_framework import serializers

from .models import Payment, PaymentLog


class PaymentLogSerializer(serializers.ModelSerializer):
    class Meta:
        model = PaymentLog
        fields = ['id', 'message', 'created_at']


class PaymentSerializer(serializers.ModelSerializer):
    logs = PaymentLogSerializer(many=True, read_only=True)

    class Meta:
        model = Payment
        fields = [
            'id', 'order_id', 'method', 'status', 'amount', 'transaction_code',
            'raw_response', 'logs', 'created_at', 'updated_at'
        ]
