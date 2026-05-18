import re
import unicodedata

from rest_framework import generics, permissions
from rest_framework.response import Response
from rest_framework.views import APIView

from behaviors.models import UserBehavior
from carts.models import Cart
from orders.models import Order
from products.models import Product
from .knowledge_graph import (
    GraphUnavailable,
    check_connection,
    graph_counts,
    recent_user_context,
    recommend_products,
    sync_graph,
)
from .models import ChatMessage
from .serializers import ChatMessageSerializer


def normalize_text(value):
    value = unicodedata.normalize('NFD', value or '')
    value = ''.join(char for char in value if unicodedata.category(char) != 'Mn')
    return value.lower()


def contains_any(text, keywords):
    return any(keyword in text for keyword in keywords)


def format_price(value):
    return f"{float(value):,.0f} VND".replace(',', '.')


def product_line(product):
    category = product.category.name if product.category else 'Chưa phân loại'
    stock = product.inventory.available_quantity if hasattr(product, 'inventory') else 0
    return f"{product.name} - {format_price(product.price)} - {category} - còn {stock} sản phẩm"


def product_records_line(item):
    return f"{item['name']} - {format_price(item['price'])} - {item['category']}"


def active_products():
    return Product.objects.select_related('category', 'inventory').filter(is_active=True)


def answer_highest_price():
    product = active_products().order_by('-price').first()
    if not product:
        return 'Hiện chưa có sản phẩm nào trong hệ thống.', 'Product Catalog'
    return 'Sản phẩm có giá cao nhất hiện tại là: ' + product_line(product) + '.', 'Product Catalog'


def answer_lowest_price():
    product = active_products().order_by('price').first()
    if not product:
        return 'Hiện chưa có sản phẩm nào trong hệ thống.', 'Product Catalog'
    return 'Sản phẩm có giá thấp nhất hiện tại là: ' + product_line(product) + '.', 'Product Catalog'


def answer_featured_products(limit=5):
    products = list(active_products().filter(is_featured=True).order_by('-created_at')[:limit])
    if not products:
        products = list(active_products().order_by('-created_at')[:limit])
    if not products:
        return 'Hiện chưa có sản phẩm nào để gợi ý.', 'Product Catalog'
    return 'Một vài sản phẩm nổi bật bạn có thể tham khảo: ' + '; '.join(product_line(product) for product in products) + '.', 'Product Catalog'


def extract_budget(text):
    match = re.search(r'(?:duoi|duoi|nho hon|<=|toi da|max)\s*([0-9][0-9\.\,]*)', text)
    if not match:
        return None
    raw = match.group(1).replace('.', '').replace(',', '')
    try:
        return int(raw)
    except ValueError:
        return None


def answer_budget_products(text):
    budget = extract_budget(text)
    if not budget:
        return None
    products = list(active_products().filter(price__lte=budget).order_by('-price')[:5])
    if not products:
        return f'Hiện chưa có sản phẩm nào dưới {format_price(budget)}.', 'Product Catalog'
    return f'Các sản phẩm dưới {format_price(budget)} phù hợp để tham khảo: ' + '; '.join(product_line(product) for product in products) + '.', 'Product Catalog'


def answer_category_products(text):
    category_aliases = {
        'dien tu': ['electronics', 'dien tu', 'cong nghe', 'tai nghe', 'dien thoai'],
        'thoi trang': ['fashion', 'thoi trang', 'ao', 'quan', 'jeans'],
        'nha cua': ['home', 'nha cua', 'gia dung', 'den', 'chao'],
        'lam dep': ['beauty', 'lam dep', 'my pham', 'serum', 'kem chong nang'],
        'the thao': ['sports', 'the thao', 'giay', 'balo'],
    }
    for label, aliases in category_aliases.items():
        if contains_any(text, aliases):
            products = list(
                active_products()
                .filter(category__name__icontains=label.split()[0])
                .order_by('-is_featured', '-created_at')[:5]
            )
            if not products:
                products = [
                    product for product in active_products().order_by('-is_featured', '-created_at')
                    if product.category and normalize_text(product.category.name) in aliases
                ][:5]
            if products:
                return f'Nhóm {label} đang có các sản phẩm đáng chú ý: ' + '; '.join(product_line(product) for product in products) + '.', 'Product Catalog'
    return None


def graph_recommendation_answer(user_id):
    products = recommend_products(user_id, limit=5)
    if not products:
        return None
    names = [product_records_line(item) for item in products]
    return 'Dựa trên lịch sử tương tác trong Neo4j, tôi gợi ý cho bạn: ' + '; '.join(names) + '.', 'Neo4j KB Graph'


def graph_behavior_answer(user_id):
    context = recent_user_context(user_id, limit=8)
    if not context:
        return None
    action_labels = {
        'VIEWED': 'đã xem',
        'CLICKED': 'đã click',
        'ADDED_TO_CART': 'đã thêm vào giỏ',
        'PURCHASED': 'đã mua',
        'REMOVED_FROM_CART': 'đã xóa khỏi giỏ',
    }
    items = [f"{action_labels.get(item['action'], item['action'].lower())} {item['product']}" for item in context]
    return 'Neo4j ghi nhận các hành vi gần đây của bạn: ' + '; '.join(items) + '.', 'Neo4j KB Graph'


def build_answer(user_id, message):
    normalized = normalize_text(message)

    budget_answer = answer_budget_products(normalized)
    if budget_answer:
        return budget_answer

    if contains_any(normalized, ['gia cao nhat', 'dat nhat', 'mac nhat', 'cao nhat', 'expensive', 'highest price']):
        return answer_highest_price()

    if contains_any(normalized, ['gia thap nhat', 're nhat', 'thap nhat', 'cheap', 'lowest price']):
        return answer_lowest_price()

    if contains_any(normalized, ['hanh vi', 'hành vi', 'da xem', 'đã xem', 'clicked', 'click', 'view']):
        try:
            graph_answer = graph_behavior_answer(user_id)
            if graph_answer:
                return graph_answer
        except Exception:
            pass

    category_answer = answer_category_products(normalized)
    if category_answer and contains_any(normalized, ['san pham', 'goi y', 'co gi', 'mua', 'tim']):
        return category_answer

    if contains_any(normalized, ['gio hang', 'giỏ hàng', 'cart']):
        cart = Cart.objects.filter(user_id=user_id).prefetch_related('items__product').first()
        if not cart or not cart.items.exists():
            return 'Giỏ hàng của bạn hiện đang trống.', 'Local Cart Data'
        names = [f'{item.product.name} x {item.quantity}' for item in cart.items.all()]
        return 'Trong giỏ hàng của bạn có: ' + ', '.join(names) + '.', 'Local Cart Data'

    if contains_any(normalized, ['don hang', 'đơn hàng', 'order']):
        orders = Order.objects.filter(user_id=user_id)[:5]
        if not orders:
            return 'Bạn chưa có đơn hàng nào.', 'Local Order Data'
        summary = [f'#{order.id} - {order.status} - {order.total}' for order in orders]
        return 'Các đơn hàng gần đây của bạn: ' + '; '.join(summary) + '.', 'Local Order Data'

    if contains_any(normalized, ['goi y', 'gợi ý', 'recommend', 'san pham phu hop']):
        try:
            graph_answer = graph_recommendation_answer(user_id)
            if graph_answer:
                return graph_answer
        except Exception:
            pass

        category_ids = UserBehavior.objects.filter(user_id=user_id, product__category_id__isnull=False).values_list(
            'product__category_id', flat=True
        ).distinct()
        products = Product.objects.filter(is_active=True, category_id__in=category_ids)[:5]
        if not products:
            products = Product.objects.filter(is_active=True, is_featured=True)[:5]
        names = [product.name for product in products]
        return 'Sản phẩm gợi ý cho bạn: ' + ', '.join(names) + '.', 'Behavior Recommendation'

    if contains_any(normalized, ['san pham', 'mua gi', 'tu van', 'tu van mua hang', 'ban gi']):
        return answer_featured_products()

    return (
        'Tôi là trợ lý mua hàng. Bạn có thể hỏi: sản phẩm giá cao nhất, sản phẩm rẻ nhất, '
        'sản phẩm dưới một mức giá, gợi ý sản phẩm cho tôi, giỏ hàng của tôi, hoặc đơn hàng gần đây.',
        'Shopping Assistant',
    )


class ChatView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        user_id = request.data.get('user_id')
        message = request.data.get('message', '')
        answer, source = build_answer(user_id, message)
        chat = ChatMessage.objects.create(user_id=user_id, message=message, answer=answer, source=source)
        return Response(ChatMessageSerializer(chat).data)


class ChatHistoryView(generics.ListAPIView):
    serializer_class = ChatMessageSerializer
    permission_classes = [permissions.AllowAny]

    def get_queryset(self):
        return ChatMessage.objects.filter(user_id=self.kwargs['user_id'])


class GraphStatusView(APIView):
    permission_classes = [permissions.AllowAny]

    def get(self, _request):
        try:
            return Response({**check_connection(), **graph_counts()})
        except Exception as exc:
            return Response({'connected': False, 'detail': str(exc)}, status=503)


class GraphSyncView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        try:
            result = sync_graph(
                include_csv=bool(request.data.get('include_csv', True)),
                reset=bool(request.data.get('reset', False)),
            )
        except Exception as exc:
            return Response({'detail': str(exc)}, status=503)
        return Response(result)


class GraphRecommendationView(APIView):
    permission_classes = [permissions.AllowAny]

    def get(self, _request, user_id):
        try:
            return Response(recommend_products(user_id, limit=10))
        except Exception as exc:
            return Response({'detail': str(exc)}, status=503)
