from rest_framework import serializers

from .models import Category, Product, ProductInventory, ProductReview


class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ['id', 'name', 'slug', 'description']


class ProductInventorySerializer(serializers.ModelSerializer):
    available_quantity = serializers.IntegerField(read_only=True)

    class Meta:
        model = ProductInventory
        fields = ['quantity', 'reserved_quantity', 'available_quantity']


class ProductReviewSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProductReview
        fields = ['id', 'user_id', 'rating', 'comment', 'created_at']


class ProductSerializer(serializers.ModelSerializer):
    category = CategorySerializer(read_only=True)
    category_id = serializers.PrimaryKeyRelatedField(
        queryset=Category.objects.all(), source='category', write_only=True, required=False, allow_null=True
    )
    inventory = ProductInventorySerializer(required=False)
    average_rating = serializers.SerializerMethodField()

    class Meta:
        model = Product
        fields = [
            'id', 'category', 'category_id', 'name', 'sku', 'brand', 'description', 'price', 'image_url',
            'is_featured', 'is_active', 'inventory', 'average_rating', 'created_at', 'updated_at'
        ]

    def get_average_rating(self, obj):
        reviews = obj.reviews.all()
        if not reviews:
            return None
        return round(sum(review.rating for review in reviews) / reviews.count(), 2)

    def create(self, validated_data):
        inventory_data = validated_data.pop('inventory', None)
        product = Product.objects.create(**validated_data)
        ProductInventory.objects.create(product=product, **(inventory_data or {}))
        return product

    def update(self, instance, validated_data):
        inventory_data = validated_data.pop('inventory', None)
        for key, value in validated_data.items():
            setattr(instance, key, value)
        instance.save()
        if inventory_data is not None:
            inventory, _ = ProductInventory.objects.get_or_create(product=instance)
            for key, value in inventory_data.items():
                setattr(inventory, key, value)
            inventory.save()
        return instance
