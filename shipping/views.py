from rest_framework import generics, permissions
from rest_framework.response import Response
from rest_framework.views import APIView

from orders.models import Order
from .models import Shipment, ShippingStatusHistory
from .serializers import ShipmentSerializer


class ShipmentCreateView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        order = Order.objects.get(pk=request.data['order_id'])
        shipment, _ = Shipment.objects.get_or_create(
            order=order,
            defaults={
                'shipping_fee': request.data.get('shipping_fee', order.shipping_fee),
                'address': request.data.get('address', order.shipping_address),
                'carrier': request.data.get('carrier', 'Local Courier'),
            },
        )
        ShippingStatusHistory.objects.get_or_create(shipment=shipment, status=shipment.status, note='Shipment created.')
        return Response(ShipmentSerializer(shipment).data)


class ShipmentByOrderView(generics.RetrieveAPIView):
    serializer_class = ShipmentSerializer
    permission_classes = [permissions.AllowAny]
    lookup_url_kwarg = 'order_id'

    def get_object(self):
        return Shipment.objects.prefetch_related('status_history').get(order_id=self.kwargs['order_id'])


class ShipmentStatusUpdateView(APIView):
    permission_classes = [permissions.AllowAny]

    def put(self, request, pk):
        shipment = Shipment.objects.get(pk=pk)
        shipment.status = request.data['status']
        shipment.tracking_code = request.data.get('tracking_code', shipment.tracking_code)
        shipment.save(update_fields=['status', 'tracking_code', 'updated_at'])
        ShippingStatusHistory.objects.create(shipment=shipment, status=shipment.status, note=request.data.get('note', ''))
        return Response(ShipmentSerializer(shipment).data)


class ShippingFeeView(APIView):
    permission_classes = [permissions.AllowAny]

    def get(self, request):
        province = (request.query_params.get('province') or '').lower()
        fee = 25000
        if province and province not in ['ho chi minh', 'hcm', 'ha noi', 'hanoi']:
            fee = 35000
        return Response({'province': request.query_params.get('province', ''), 'shipping_fee': fee})
