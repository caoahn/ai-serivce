import csv

from django.http import HttpResponse
from django.utils import timezone
from rest_framework import generics, permissions
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import UserBehavior
from .serializers import UserBehaviorSerializer


class BehaviorLogView(generics.CreateAPIView):
    serializer_class = UserBehaviorSerializer
    permission_classes = [permissions.AllowAny]

    def perform_create(self, serializer):
        if not serializer.validated_data.get('timestamp'):
            serializer.save(timestamp=timezone.now())
        else:
            serializer.save()


class UserBehaviorListView(generics.ListAPIView):
    serializer_class = UserBehaviorSerializer
    permission_classes = [permissions.AllowAny]

    def get_queryset(self):
        return UserBehavior.objects.select_related('product', 'product__category').filter(user_id=self.kwargs['user_id'])


class BehaviorExportCsvView(APIView):
    permission_classes = [permissions.AllowAny]

    def get(self, _request):
        response = HttpResponse(content_type='text/csv')
        response['Content-Disposition'] = 'attachment; filename="data_user500.csv"'
        writer = csv.writer(response)
        writer.writerow(['user_id', 'product_id', 'action', 'timestamp', 'category', 'price', 'product_name', 'session_id'])
        queryset = UserBehavior.objects.select_related('product', 'product__category').order_by('user_id', 'timestamp')
        for item in queryset:
            product = item.product
            writer.writerow([
                item.user_id,
                product.id if product else '',
                item.action,
                item.timestamp.isoformat(),
                product.category.name if product and product.category else '',
                product.price if product else '',
                product.name if product else '',
                item.session_id,
            ])
        return response


class BehaviorStatsView(APIView):
    permission_classes = [permissions.AllowAny]

    def get(self, _request):
        total = UserBehavior.objects.count()
        users = UserBehavior.objects.values('user_id').distinct().count()
        return Response({'total_behaviors': total, 'total_users': users})
