import csv
import json
import random

from django.utils import timezone
from rest_framework import permissions
from rest_framework.response import Response
from rest_framework.views import APIView

from products.models import Category, Product
from .ml.dependencies import dependency_error_payload, missing_ml_dependencies
from .ml.paths import COMPARISON_REPORT, DATA_FILE, ensure_ai_dirs
from .ml.predictor import predict_next_action
from .ml.training import train_all_models

ACTIONS = ['view', 'click', 'add_to_cart', 'search', 'purchase', 'remove_from_cart']
BEHAVIOR_TEMPLATES = [
    ('high_intent', ['search', 'view', 'click', 'view', 'add_to_cart', 'purchase'], 32),
    ('compare_then_buy', ['search', 'view', 'click', 'view', 'click', 'add_to_cart', 'purchase'], 24),
    ('browse_only', ['search', 'view', 'click', 'view', 'click'], 18),
    ('cart_abandon', ['view', 'click', 'add_to_cart', 'remove_from_cart', 'view'], 14),
    ('quick_purchase', ['view', 'click', 'add_to_cart', 'purchase'], 12),
    ('deep_research_buy', ['search', 'view', 'view', 'click', 'view', 'click', 'view', 'add_to_cart', 'purchase'], 16),
    ('deep_research_abandon', ['view', 'search', 'view', 'click', 'view', 'click', 'view', 'add_to_cart', 'remove_from_cart'], 12),
]


def rule_based_prediction(actions):
    if not actions:
        return 'view', 0.55
    if actions[-1] in ['view', 'click']:
        return 'add_to_cart', 0.82
    if actions[-1] == 'add_to_cart':
        return 'purchase', 0.76
    return random.choice(['view', 'click', 'add_to_cart']), 0.64


def choose_behavior_template():
    names, sequences, weights = zip(*BEHAVIOR_TEMPLATES)
    index = random.choices(range(len(BEHAVIOR_TEMPLATES)), weights=weights, k=1)[0]
    return names[index], sequences[index]


def choose_product(products, preferred_categories):
    category_products = [product for product in products if product.category_id in preferred_categories]
    pool = category_products or products
    return random.choice(pool)


class GenerateDataView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        ensure_ai_dirs()
        user_count = int(request.data.get('user_count', 500))
        min_behaviors = int(request.data.get('min_behaviors', 8))
        products = list(Product.objects.select_related('category').all())
        if not products:
            default_category, _ = Category.objects.get_or_create(name='General', slug='general')
            products = [
                Product.objects.create(
                    category=default_category,
                    name=f'Demo Product {idx}',
                    sku=f'DEMO-{idx:03d}',
                    brand='Demo',
                    price=random.randint(50000, 1500000),
                    is_featured=idx <= 10,
                )
                for idx in range(1, 51)
            ]

        path = DATA_FILE
        rows = 0
        with path.open('w', newline='', encoding='utf-8') as file:
            writer = csv.writer(file)
            writer.writerow([
                'user_id', 'product_id', 'action', 'timestamp', 'category', 'price',
                'product_name', 'session_id', 'behavior_pattern'
            ])
            category_ids = list({product.category_id for product in products if product.category_id})
            for user_idx in range(1, user_count + 1):
                preferred_categories = random.sample(category_ids, k=min(len(category_ids), random.randint(1, 2))) if category_ids else []
                target_behaviors = min_behaviors + random.randint(10, 18)
                behavior_idx = 0
                session_idx = 0
                base_time = timezone.now() - timezone.timedelta(days=random.randint(1, 90))
                while behavior_idx < target_behaviors:
                    pattern_name, pattern_actions = choose_behavior_template()
                    primary_product = choose_product(products, preferred_categories)
                    comparison_product = choose_product(products, preferred_categories)
                    for step_idx, action in enumerate(pattern_actions):
                        product = primary_product if step_idx % 2 == 0 else comparison_product
                        timestamp = base_time + timezone.timedelta(
                            days=session_idx,
                            minutes=step_idx * random.randint(2, 8) + behavior_idx,
                        )
                        writer.writerow([
                            user_idx,
                            product.id,
                            action,
                            timestamp.isoformat(),
                            product.category.name if product.category else '',
                            product.price,
                            product.name,
                            f'S{user_idx:03d}-{session_idx:03d}',
                            pattern_name,
                        ])
                        rows += 1
                        behavior_idx += 1
                    session_idx += 1
        return Response({'file': str(path), 'users': user_count, 'rows': rows})


class TrainModelView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        missing = missing_ml_dependencies()
        if missing:
            return Response(dependency_error_payload(), status=503)
        try:
            result = train_all_models(
                sequence_length=int(request.data.get('sequence_length', 7)),
                epochs=int(request.data.get('epochs', 10)),
                batch_size=int(request.data.get('batch_size', 64)),
                learning_rate=float(request.data.get('learning_rate', 0.003)),
            )
        except Exception as exc:
            return Response({'detail': str(exc)}, status=400)
        return Response(result)


class EvaluateModelView(APIView):
    permission_classes = [permissions.AllowAny]

    def get(self, _request):
        if not COMPARISON_REPORT.exists():
            return Response({'detail': 'No training report found. Call POST /api/ai/train/ first.'}, status=404)
        return Response(json.loads(COMPARISON_REPORT.read_text(encoding='utf-8')))


class PredictActionView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        actions = request.data.get('actions', [])
        missing = missing_ml_dependencies()
        if not missing:
            try:
                prediction = predict_next_action(actions)
                return Response({'user_id': request.data.get('user_id'), **prediction})
            except FileNotFoundError:
                pass

        predicted, confidence = rule_based_prediction(actions)
        return Response({
            'user_id': request.data.get('user_id'),
            'predicted_next_action': predicted,
            'confidence': confidence,
            'model': 'rule_based_fallback',
            'missing_dependencies': missing,
        })


class RecommendationView(APIView):
    permission_classes = [permissions.AllowAny]

    def get(self, _request, user_id):
        from behaviors.models import UserBehavior
        from products.serializers import ProductSerializer

        category_ids = UserBehavior.objects.filter(user_id=user_id, product__category_id__isnull=False).values_list(
            'product__category_id', flat=True
        ).distinct()
        products = Product.objects.filter(is_active=True, category_id__in=category_ids).select_related('category', 'inventory')[:10]
        if not products:
            products = Product.objects.filter(is_active=True, is_featured=True).select_related('category', 'inventory')[:10]
        return Response(ProductSerializer(products, many=True).data)
