from rest_framework import serializers

from .models import UserBehavior


class UserBehaviorSerializer(serializers.ModelSerializer):
    product_id = serializers.IntegerField(required=False, allow_null=True)
    product_name = serializers.CharField(source='product.name', read_only=True)
    category = serializers.CharField(source='product.category.name', read_only=True)
    price = serializers.DecimalField(source='product.price', max_digits=12, decimal_places=2, read_only=True)

    class Meta:
        model = UserBehavior
        fields = [
            'id', 'user_id', 'product_id', 'product_name', 'category', 'price', 'action',
            'timestamp', 'session_id', 'search_keyword', 'metadata', 'created_at'
        ]
