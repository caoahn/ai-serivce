from django.db.models import Q
from rest_framework import decorators, permissions, viewsets
from rest_framework.response import Response

from behaviors.models import UserBehavior
from .models import Category, Product
from .serializers import CategorySerializer, ProductSerializer


class CategoryViewSet(viewsets.ModelViewSet):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer
    permission_classes = [permissions.AllowAny]


class ProductViewSet(viewsets.ModelViewSet):
    serializer_class = ProductSerializer
    permission_classes = [permissions.AllowAny]

    def get_queryset(self):
        queryset = Product.objects.select_related('category', 'inventory').prefetch_related('reviews').filter(is_active=True)
        search = self.request.query_params.get('q') or self.request.query_params.get('search')
        category = self.request.query_params.get('category')
        brand = self.request.query_params.get('brand')
        min_price = self.request.query_params.get('min_price')
        max_price = self.request.query_params.get('max_price')

        if search:
            queryset = queryset.filter(Q(name__icontains=search) | Q(description__icontains=search) | Q(brand__icontains=search))
        if category:
            queryset = queryset.filter(Q(category_id=category) | Q(category__slug=category))
        if brand:
            queryset = queryset.filter(brand__icontains=brand)
        if min_price:
            queryset = queryset.filter(price__gte=min_price)
        if max_price:
            queryset = queryset.filter(price__lte=max_price)
        return queryset

    @decorators.action(detail=False, methods=['get'], url_path='featured')
    def featured(self, request):
        products = self.get_queryset().filter(is_featured=True)[:12]
        return Response(self.get_serializer(products, many=True).data)

    @decorators.action(detail=False, methods=['get'], url_path='search')
    def search(self, request):
        return self.list(request)

    @decorators.action(detail=False, methods=['get'], url_path='recommendations')
    def recommendations(self, request):
        user_id = request.query_params.get('user_id')
        products = Product.objects.select_related('category', 'inventory').filter(is_active=True)
        if user_id:
            category_ids = (
                UserBehavior.objects.filter(user_id=user_id, product__category_id__isnull=False)
                .values_list('product__category_id', flat=True)
                .distinct()
            )
            recommended = products.filter(category_id__in=category_ids).exclude(
                id__in=UserBehavior.objects.filter(user_id=user_id, action='purchase').values_list('product_id', flat=True)
            )[:10]
            if recommended:
                return Response(self.get_serializer(recommended, many=True).data)
        fallback = products.filter(is_featured=True)[:10] or products[:10]
        return Response(self.get_serializer(fallback, many=True).data)
