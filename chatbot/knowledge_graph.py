import csv
from contextlib import contextmanager

from django.conf import settings

from ai_service.ml.paths import DATA_FILE
from behaviors.models import UserBehavior
from orders.models import Order
from products.models import Category, Product


ACTION_RELATIONSHIP = {
    'view': 'VIEWED',
    'click': 'CLICKED',
    'add_to_cart': 'ADDED_TO_CART',
    'purchase': 'PURCHASED',
    'remove_from_cart': 'REMOVED_FROM_CART',
}


class GraphUnavailable(Exception):
    pass


def _driver():
    try:
        from neo4j import GraphDatabase
    except ImportError as exc:
        raise GraphUnavailable('neo4j Python driver is not installed. Run: py -3.12 -m pip install neo4j') from exc
    return GraphDatabase.driver(settings.NEO4J_URI, auth=(settings.NEO4J_USERNAME, settings.NEO4J_PASSWORD))


@contextmanager
def graph_session():
    driver = _driver()
    try:
        with driver.session(database=settings.NEO4J_DATABASE) as session:
            yield session
    finally:
        driver.close()


def check_connection():
    with graph_session() as session:
        value = session.run('RETURN 1 AS ok').single()['ok']
    return {'connected': value == 1, 'uri': settings.NEO4J_URI}


def ensure_constraints(session):
    statements = [
        'CREATE CONSTRAINT user_id IF NOT EXISTS FOR (u:User) REQUIRE u.user_id IS UNIQUE',
        'CREATE CONSTRAINT product_id IF NOT EXISTS FOR (p:Product) REQUIRE p.product_id IS UNIQUE',
        'CREATE CONSTRAINT category_id IF NOT EXISTS FOR (c:Category) REQUIRE c.category_id IS UNIQUE',
        'CREATE CONSTRAINT order_id IF NOT EXISTS FOR (o:Order) REQUIRE o.order_id IS UNIQUE',
        'CREATE CONSTRAINT keyword_value IF NOT EXISTS FOR (k:SearchKeyword) REQUIRE k.value IS UNIQUE',
    ]
    for statement in statements:
        session.run(statement)


def reset_graph():
    with graph_session() as session:
        session.run('MATCH (n) DETACH DELETE n')
        ensure_constraints(session)
    return {'reset': True}


def sync_catalog(session):
    categories = Category.objects.all()
    for category in categories:
        session.run(
            '''
            MERGE (c:Category {category_id: $category_id})
            SET c.name = $name, c.slug = $slug
            ''',
            category_id=str(category.id),
            name=category.name,
            slug=category.slug,
        )

    products = Product.objects.select_related('category').all()
    for product in products:
        session.run(
            '''
            MERGE (p:Product {product_id: $product_id})
            SET p.name = $name,
                p.sku = $sku,
                p.brand = $brand,
                p.price = $price,
                p.is_active = $is_active
            WITH p
            OPTIONAL MATCH (old:Category)<-[r:BELONGS_TO]-(p)
            DELETE r
            WITH p
            MATCH (c:Category {category_id: $category_id})
            MERGE (p)-[:BELONGS_TO]->(c)
            ''',
            product_id=str(product.id),
            name=product.name,
            sku=product.sku,
            brand=product.brand,
            price=float(product.price),
            is_active=product.is_active,
            category_id=str(product.category_id) if product.category_id else '',
        )
    return {'categories': categories.count(), 'products': products.count()}


def _merge_behavior(session, user_id, product_id, action, timestamp, session_id='', keyword=''):
    session.run(
        'MERGE (u:User {user_id: $user_id}) SET u.user_id = $user_id',
        user_id=str(user_id),
    )
    if action == 'search':
        value = keyword or 'product search'
        session.run(
            '''
            MATCH (u:User {user_id: $user_id})
            MERGE (k:SearchKeyword {value: $value})
            MERGE (u)-[r:SEARCHED {timestamp: $timestamp, session_id: $session_id}]->(k)
            ''',
            user_id=str(user_id),
            value=value,
            timestamp=str(timestamp),
            session_id=session_id or '',
        )
        return

    relationship = ACTION_RELATIONSHIP.get(action)
    if not relationship or not product_id:
        return
    query = f'''
    MATCH (u:User {{user_id: $user_id}})
    MATCH (p:Product {{product_id: $product_id}})
    MERGE (u)-[r:{relationship} {{timestamp: $timestamp, session_id: $session_id}}]->(p)
    SET r.action = $action
    '''
    session.run(
        query,
        user_id=str(user_id),
        product_id=str(product_id),
        timestamp=str(timestamp),
        session_id=session_id or '',
        action=action,
    )


def sync_database_behaviors(session):
    behaviors = UserBehavior.objects.select_related('product').order_by('timestamp')
    count = 0
    for behavior in behaviors:
        _merge_behavior(
            session,
            user_id=behavior.user_id,
            product_id=behavior.product_id,
            action=behavior.action,
            timestamp=behavior.timestamp.isoformat(),
            session_id=behavior.session_id,
            keyword=behavior.search_keyword,
        )
        count += 1
    return count


def sync_csv_behaviors(session, csv_path=DATA_FILE, limit=None):
    if not csv_path.exists():
        return 0
    count = 0
    with csv_path.open('r', encoding='utf-8', newline='') as file:
        reader = csv.DictReader(file)
        for row in reader:
            if limit and count >= limit:
                break
            _merge_behavior(
                session,
                user_id=row.get('user_id'),
                product_id=row.get('product_id'),
                action=row.get('action'),
                timestamp=row.get('timestamp'),
                session_id=row.get('session_id', ''),
                keyword=row.get('category') or row.get('search_keyword', ''),
            )
            count += 1
    return count


def sync_orders(session):
    orders = Order.objects.prefetch_related('items').all()
    item_count = 0
    for order in orders:
        session.run(
            '''
            MERGE (u:User {user_id: $user_id})
            MERGE (o:Order {order_id: $order_id})
            SET o.status = $status,
                o.total = $total,
                o.created_at = $created_at
            MERGE (u)-[:PLACED]->(o)
            ''',
            user_id=str(order.user_id),
            order_id=str(order.id),
            status=order.status,
            total=float(order.total),
            created_at=order.created_at.isoformat(),
        )
        for item in order.items.all():
            session.run(
                '''
                MATCH (o:Order {order_id: $order_id})
                MATCH (p:Product {product_id: $product_id})
                MERGE (o)-[r:CONTAINS]->(p)
                SET r.quantity = $quantity, r.price = $price
                ''',
                order_id=str(order.id),
                product_id=str(item.product_id),
                quantity=item.quantity,
                price=float(item.price),
            )
            item_count += 1
    return {'orders': orders.count(), 'order_items': item_count}


def sync_graph(include_csv=True, reset=False):
    if reset:
        reset_graph()
    with graph_session() as session:
        ensure_constraints(session)
        catalog = sync_catalog(session)
        db_behaviors = sync_database_behaviors(session)
        csv_behaviors = sync_csv_behaviors(session) if include_csv else 0
        orders = sync_orders(session)
        summary = session.run(
            '''
            MATCH (n)
            WITH count(n) AS nodes
            MATCH ()-[r]->()
            RETURN nodes, count(r) AS relationships
            '''
        ).single()
    return {
        **catalog,
        'database_behaviors': db_behaviors,
        'csv_behaviors': csv_behaviors,
        **orders,
        'nodes': summary['nodes'],
        'relationships': summary['relationships'],
    }


def recommend_products(user_id, limit=5):
    with graph_session() as session:
        records = session.run(
            '''
            MATCH (u:User {user_id: $user_id})-[r:CLICKED|VIEWED|ADDED_TO_CART|PURCHASED]->(p:Product)-[:BELONGS_TO]->(c:Category)<-[:BELONGS_TO]-(rec:Product)
            WHERE rec.is_active = true
            WITH u, rec, c,
                 sum(CASE type(r)
                     WHEN 'PURCHASED' THEN 5
                     WHEN 'ADDED_TO_CART' THEN 4
                     WHEN 'CLICKED' THEN 2
                     ELSE 1
                 END) AS category_score
            OPTIONAL MATCH (u)-[own:VIEWED|CLICKED|ADDED_TO_CART|PURCHASED]->(rec)
            WITH rec, c, category_score, count(own) AS own_count
            RETURN rec.product_id AS product_id,
                   rec.name AS name,
                   rec.price AS price,
                   c.name AS category,
                   category_score - own_count AS score
            ORDER BY score DESC, rec.name ASC
            LIMIT $limit
            ''',
            user_id=str(user_id),
            limit=limit,
        )
        results = [dict(record) for record in records]
        if results:
            return results
        fallback = session.run(
            '''
            MATCH (rec:Product)-[:BELONGS_TO]->(c:Category)
            WHERE rec.is_active = true
            RETURN rec.product_id AS product_id,
                   rec.name AS name,
                   rec.price AS price,
                   c.name AS category,
                   0 AS score
            ORDER BY rec.name ASC
            LIMIT $limit
            ''',
            limit=limit,
        )
        return [dict(record) for record in fallback]


def recent_user_context(user_id, limit=8):
    with graph_session() as session:
        records = session.run(
            '''
            MATCH (u:User {user_id: $user_id})-[r:VIEWED|CLICKED|ADDED_TO_CART|PURCHASED|REMOVED_FROM_CART]->(p:Product)
            RETURN type(r) AS action,
                   p.name AS product,
                   p.product_id AS product_id,
                   r.timestamp AS timestamp
            ORDER BY r.timestamp DESC
            LIMIT $limit
            ''',
            user_id=str(user_id),
            limit=limit,
        )
        return [dict(record) for record in records]


def graph_counts():
    with graph_session() as session:
        return dict(session.run(
            '''
            MATCH (n)
            WITH labels(n)[0] AS label, count(n) AS count
            RETURN collect({label: label, count: count}) AS nodes
            '''
        ).single())
