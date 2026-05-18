import csv
import random
from decimal import Decimal
from pathlib import Path

from django.core.management.base import BaseCommand
from django.utils import timezone

from ai_service.ml.paths import DATA_DIR, ensure_ai_dirs
from products.models import Product

HEADERS = [
    'user_id',
    'product_id',
    'action',
    'timestamp',
    'category',
    'price',
    'product_name',
    'session_id',
    'behavior_pattern',
]

FALLBACK_PRODUCTS = [
    {'id': 1001, 'name': 'Ao thun basic cotton', 'category': 'Fashion', 'price': Decimal('159000')},
    {'id': 1002, 'name': 'Quan jeans slim fit', 'category': 'Fashion', 'price': Decimal('429000')},
    {'id': 1003, 'name': 'Tai nghe bluetooth compact', 'category': 'Electronics', 'price': Decimal('690000')},
    {'id': 1004, 'name': 'Ban phim co mini', 'category': 'Electronics', 'price': Decimal('1290000')},
    {'id': 1005, 'name': 'Balo laptop chong nuoc', 'category': 'Office', 'price': Decimal('499000')},
    {'id': 1006, 'name': 'Binh giu nhiet inox', 'category': 'Home', 'price': Decimal('249000')},
    {'id': 1007, 'name': 'Giay sneaker daily', 'category': 'Sports', 'price': Decimal('799000')},
    {'id': 1008, 'name': 'May xay sinh to mini', 'category': 'Home', 'price': Decimal('549000')},
]

PRICE_SENSITIVE_PATTERNS = [
    ('compare_low_price_buy', ['search', 'view', 'click', 'view', 'add_to_cart', 'purchase'], 28),
    ('compare_then_abandon', ['search', 'view', 'click', 'view', 'add_to_cart', 'remove_from_cart', 'view'], 24),
    ('discount_hunter', ['search', 'view', 'search', 'view', 'click', 'add_to_cart', 'purchase'], 22),
    ('browse_without_buy', ['search', 'view', 'click', 'view', 'click', 'view'], 18),
    ('cart_cleanup', ['view', 'add_to_cart', 'view', 'remove_from_cart', 'search', 'view'], 12),
]

LOYAL_INTENT_PATTERNS = [
    ('repeat_category_buy', ['view', 'click', 'view', 'add_to_cart', 'purchase'], 34),
    ('fast_reorder', ['view', 'add_to_cart', 'purchase'], 22),
    ('research_premium_buy', ['search', 'view', 'view', 'click', 'view', 'add_to_cart', 'purchase'], 24),
    ('upsell_explore', ['purchase', 'view', 'click', 'add_to_cart', 'purchase'], 12),
    ('loyal_browse', ['view', 'click', 'view', 'click', 'view'], 8),
]


class Command(BaseCommand):
    help = 'Generate two extra CSV behavior datasets with different behavior distributions.'

    def add_arguments(self, parser):
        parser.add_argument('--users', type=int, default=500)
        parser.add_argument('--min-behaviors', type=int, default=12)
        parser.add_argument('--seed', type=int, default=20260518)
        parser.add_argument('--output-dir', type=str, default=str(DATA_DIR))

    def handle(self, *args, **options):
        ensure_ai_dirs()
        rng = random.Random(options['seed'])
        products = self._load_products()
        output_dir = Path(options['output_dir'])
        output_dir.mkdir(parents=True, exist_ok=True)

        files = [
            (
                output_dir / 'data_user500_price_sensitive.csv',
                PRICE_SENSITIVE_PATTERNS,
                'price_sensitive',
                self._choose_price_sensitive_product,
            ),
            (
                output_dir / 'data_user500_loyal_intent.csv',
                LOYAL_INTENT_PATTERNS,
                'loyal_intent',
                self._choose_loyal_product,
            ),
        ]

        results = []
        for path, patterns, segment, chooser in files:
            rows = self._write_dataset(
                path=path,
                products=products,
                patterns=patterns,
                segment=segment,
                chooser=chooser,
                user_count=options['users'],
                min_behaviors=options['min_behaviors'],
                rng=rng,
            )
            results.append((path, rows))

        for path, rows in results:
            self.stdout.write(self.style.SUCCESS(f'Generated {path} ({rows} rows)'))

    def _load_products(self):
        queryset = Product.objects.select_related('category').filter(is_active=True)
        products = []
        for product in queryset:
            products.append({
                'id': product.id,
                'name': product.name,
                'category': product.category.name if product.category else 'General',
                'price': product.price,
            })
        return products or FALLBACK_PRODUCTS

    def _choose_pattern(self, patterns, rng):
        total_weight = sum(weight for _name, _actions, weight in patterns)
        pick = rng.uniform(0, total_weight)
        current = 0
        for name, actions, weight in patterns:
            current += weight
            if current >= pick:
                return name, actions
        return patterns[-1][0], patterns[-1][1]

    def _choose_price_sensitive_product(self, products, preferred_category, rng):
        pool = [product for product in products if product['category'] == preferred_category] or products
        sorted_pool = sorted(pool, key=lambda item: item['price'])
        low_price_pool = sorted_pool[:max(2, len(sorted_pool) // 2)]
        return rng.choice(low_price_pool)

    def _choose_loyal_product(self, products, preferred_category, rng):
        pool = [product for product in products if product['category'] == preferred_category] or products
        sorted_pool = sorted(pool, key=lambda item: item['price'], reverse=True)
        premium_pool = sorted_pool[:max(2, len(sorted_pool) // 2)]
        return rng.choice(premium_pool)

    def _write_dataset(self, path, products, patterns, segment, chooser, user_count, min_behaviors, rng):
        categories = sorted({product['category'] for product in products})
        rows = 0
        with path.open('w', newline='', encoding='utf-8') as file:
            writer = csv.writer(file)
            writer.writerow(HEADERS)
            for user_idx in range(1, user_count + 1):
                preferred_category = rng.choice(categories)
                target_behaviors = min_behaviors + rng.randint(10, 24)
                behavior_idx = 0
                session_idx = 0
                base_time = timezone.now() - timezone.timedelta(days=rng.randint(1, 120))

                while behavior_idx < target_behaviors:
                    pattern_name, actions = self._choose_pattern(patterns, rng)
                    primary_product = chooser(products, preferred_category, rng)
                    comparison_product = chooser(products, preferred_category, rng)
                    for step_idx, action in enumerate(actions):
                        product = primary_product if step_idx % 2 == 0 else comparison_product
                        timestamp = base_time + timezone.timedelta(
                            days=session_idx,
                            minutes=(step_idx * rng.randint(3, 11)) + behavior_idx,
                        )
                        writer.writerow([
                            user_idx,
                            product['id'],
                            action,
                            timestamp.isoformat(),
                            product['category'],
                            product['price'],
                            product['name'],
                            f'{segment.upper()}-{user_idx:03d}-{session_idx:03d}',
                            pattern_name,
                        ])
                        rows += 1
                        behavior_idx += 1
                    session_idx += 1
        return rows
