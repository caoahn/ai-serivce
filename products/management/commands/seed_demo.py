from decimal import Decimal

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand
from django.utils.text import slugify

from products.models import Category, Product, ProductInventory
from users.models import UserProfile


class Command(BaseCommand):
    help = 'Seed demo users, categories, products, and inventory for local testing.'

    def handle(self, *args, **options):
        User = get_user_model()
        demo_user, created = User.objects.get_or_create(
            username='demo',
            defaults={'email': 'demo@example.com', 'first_name': 'Demo', 'last_name': 'User'},
        )
        if created:
            demo_user.set_password('Demo1234!')
            demo_user.save()
        UserProfile.objects.get_or_create(user=demo_user, defaults={'phone': '0900000000'})

        admin_user, created = User.objects.get_or_create(
            username='admin',
            defaults={'email': 'admin@example.com', 'first_name': 'Admin'},
        )
        if created:
            admin_user.set_password('Admin1234!')
            admin_user.is_staff = True
            admin_user.is_superuser = True
            admin_user.save()
        UserProfile.objects.get_or_create(user=admin_user, defaults={'phone': '0900000001', 'role': 'ADMIN'})

        categories = {}
        for name in ['Fashion', 'Electronics', 'Home', 'Beauty', 'Sports']:
            category, _ = Category.objects.get_or_create(
                slug=slugify(name),
                defaults={'name': name, 'description': f'{name} products'},
            )
            categories[name] = category

        products = [
            ('TSHIRT-001', 'Ao thun nam basic', 'Fashion', 'Routine', 159000, True),
            ('JEANS-001', 'Quan jeans slim fit', 'Fashion', 'DenimCo', 499000, True),
            ('HEADSET-001', 'Tai nghe Bluetooth ANC', 'Electronics', 'SoundMax', 1290000, True),
            ('PHONE-001', 'Dien thoai Android 5G', 'Electronics', 'NovaTech', 6990000, True),
            ('LAMP-001', 'Den ban LED chong moi mat', 'Home', 'HomeLite', 349000, False),
            ('PAN-001', 'Chao chong dinh 28cm', 'Home', 'CookPro', 399000, False),
            ('SERUM-001', 'Serum duong am HA', 'Beauty', 'GlowLab', 289000, True),
            ('SUNSCREEN-001', 'Kem chong nang SPF50', 'Beauty', 'SunCare', 219000, False),
            ('SHOES-001', 'Giay chay bo lightweight', 'Sports', 'RunFast', 899000, True),
            ('BAG-001', 'Balo the thao da nang', 'Sports', 'MoveIt', 459000, False),
        ]
        for idx, (sku, name, category_name, brand, price, featured) in enumerate(products, start=1):
            product, _ = Product.objects.update_or_create(
                sku=sku,
                defaults={
                    'name': name,
                    'category': categories[category_name],
                    'brand': brand,
                    'description': f'San pham demo cho nhom {category_name}.',
                    'price': Decimal(price),
                    'image_url': f'https://picsum.photos/seed/{sku}/600/600',
                    'is_featured': featured,
                    'is_active': True,
                },
            )
            ProductInventory.objects.update_or_create(
                product=product,
                defaults={'quantity': 50 + idx * 5, 'reserved_quantity': 0},
            )

        self.stdout.write(self.style.SUCCESS('Seeded demo data. Login: demo / Demo1234!, admin / Admin1234!'))
