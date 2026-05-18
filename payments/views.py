from rest_framework import generics, permissions
from rest_framework.response import Response
from rest_framework.views import APIView

from orders.models import Order, OrderStatusHistory
from .models import Payment, PaymentLog
from .serializers import PaymentSerializer


class PaymentDetailView(generics.RetrieveAPIView):
    queryset = Payment.objects.prefetch_related('logs')
    serializer_class = PaymentSerializer
    permission_classes = [permissions.AllowAny]


class ConfirmCodView(APIView):
    permission_classes = [permissions.AllowAny]

    def put(self, _request, pk):
        payment = Payment.objects.select_related('order').get(pk=pk)
        payment.status = Payment.STATUS_SUCCESS
        payment.transaction_code = payment.transaction_code or f'COD-{payment.order_id}'
        payment.save(update_fields=['status', 'transaction_code', 'updated_at'])
        PaymentLog.objects.create(payment=payment, message='COD payment confirmed.')
        order = payment.order
        order.status = Order.STATUS_PAID
        order.save(update_fields=['status', 'updated_at'])
        OrderStatusHistory.objects.create(order=order, status=order.status, note='COD payment confirmed.')
        return Response(PaymentSerializer(payment).data)


class PaymentCreateView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        order = Order.objects.get(pk=request.data['order_id'])
        payment, _ = Payment.objects.get_or_create(
            order=order,
            defaults={'method': request.data.get('method', order.payment_method), 'amount': order.total},
        )
        PaymentLog.objects.create(payment=payment, message='Payment create endpoint called.')
        return Response(PaymentSerializer(payment).data)


class PaymentWebhookView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        payment = Payment.objects.get(pk=request.data['payment_id'])
        payment.raw_response = request.data
        payment.status = request.data.get('status', payment.status)
        payment.save(update_fields=['raw_response', 'status', 'updated_at'])
        PaymentLog.objects.create(payment=payment, message='Webhook received.')
        return Response(PaymentSerializer(payment).data)
