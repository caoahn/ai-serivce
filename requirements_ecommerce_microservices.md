# Requirements triển khai hệ thống E-commerce Microservices

## 1. Tổng quan hệ thống

Hệ thống e-commerce được xây dựng theo kiến trúc **microservice**, backend sử dụng **Django**, database chính sử dụng **PostgreSQL**, frontend sử dụng **React**.

Hệ thống hiện có các service chính:

- `user-service`
- `product-service`
- `cart-service`
- `order-service`
- `payment-service`
- `shipping-service`

Ngoài các service trên, hệ thống cần bổ sung các module AI theo yêu cầu bài toán:

- Sinh dữ liệu hành vi người dùng `data_user500.csv`
- ML model: RNN, LSTM, BiLSTM bằng PyTorch
- Lưu model tốt nhất `model_best.pth`
- Knowledge Base Graph bằng Neo4j
- RAG chatbot dựa trên KB Graph
- Gợi ý sản phẩm dựa trên hành vi người dùng

---

## 2. Yêu cầu công nghệ bắt buộc

### 2.1 Backend

- Ngôn ngữ: Python
- Framework: Django
- API Framework: Django REST Framework
- Kiến trúc: Microservices
- Giao tiếp giữa frontend và backend: REST API
- Giao tiếp giữa các service: REST API hoặc message broker

### 2.2 Database

- Database chính: PostgreSQL
- Mỗi service nên có database/schema riêng để đảm bảo tính độc lập.
- Không nên cho service này truy cập trực tiếp database của service khác.

Ví dụ:

```text
user_db
product_db
cart_db
order_db
payment_db
shipping_db
```

### 2.3 Frontend

- Framework: React
- Giao tiếp API: Axios hoặc Fetch API
- Routing: React Router
- State management: Redux Toolkit, Zustand hoặc Context API
- UI library đề xuất: Tailwind CSS, Ant Design hoặc Material UI

---

## 3. Công nghệ đề xuất bổ sung

### 3.1 API Gateway

Nên có một API Gateway đứng trước các service để frontend chỉ gọi vào một entry point duy nhất.

Đề xuất:

- Nginx
- Django API Gateway service
- Kong Gateway
- Traefik

Vai trò:

- Điều hướng request đến đúng service
- Xử lý authentication middleware
- Rate limiting
- Logging request
- Reverse proxy

Ví dụ:

```text
Frontend React
      ↓
API Gateway
      ↓
user-service / product-service / cart-service / order-service
```

### 3.2 Message Broker

Nên dùng message broker để xử lý các nghiệp vụ bất đồng bộ.

Đề xuất:

- RabbitMQ
- Redis Queue
- Kafka

Trong đồ án, nên chọn **RabbitMQ** hoặc **Redis** vì dễ triển khai hơn Kafka.

Các use case nên dùng message broker:

- Sau khi tạo order, gửi event cho payment-service
- Sau khi thanh toán thành công, gửi event cho shipping-service
- Sau khi user click/search/add_to_cart, gửi event để lưu behavior
- Cập nhật dữ liệu Neo4j
- Gửi email xác nhận đơn hàng

### 3.3 Cache

Đề xuất sử dụng Redis.

Redis dùng cho:

- Cache danh sách sản phẩm
- Cache chi tiết sản phẩm
- Cache giỏ hàng tạm thời
- Lưu session/token blacklist
- Tăng tốc truy vấn recommendation

### 3.4 AI / ML Service

Nên tách AI thành service riêng:

```text
ai-service
```

Công nghệ đề xuất:

- Python
- Django REST Framework hoặc FastAPI
- PyTorch
- Scikit-learn
- Pandas
- Matplotlib

Vai trò của `ai-service`:

- Train RNN, LSTM, BiLSTM
- Đánh giá model
- Lưu `model_best.pth`
- Dự đoán hành vi tiếp theo của user
- Gợi ý sản phẩm
- Cung cấp API prediction cho frontend hoặc product-service

### 3.5 Graph Database

Dùng Neo4j để xây dựng Knowledge Base Graph.

Neo4j lưu các quan hệ:

```text
(User)-[:VIEWED]->(Product)
(User)-[:CLICKED]->(Product)
(User)-[:ADDED_TO_CART]->(Product)
(Product)-[:BELONGS_TO]->(Category)
(User)-[:PURCHASED]->(Product)
```

### 3.6 RAG Chatbot

Nên xây chatbot service riêng:

```text
chatbot-service
```

Công nghệ đề xuất:

- Django REST Framework hoặc FastAPI
- LangChain hoặc LlamaIndex
- Neo4j Driver
- OpenAI API, Gemini API hoặc Ollama local model

Vai trò:

- Nhận câu hỏi từ user
- Truy vấn Neo4j bằng Cypher
- Tổng hợp kết quả
- Trả lời người dùng bằng ngôn ngữ tự nhiên

---

## 4. Kiến trúc tổng thể đề xuất

```text
React Frontend
      ↓
API Gateway / Nginx
      ↓
────────────────────────────────────────────
| user-service      | PostgreSQL user_db    |
| product-service   | PostgreSQL product_db |
| cart-service      | PostgreSQL cart_db    |
| order-service     | PostgreSQL order_db   |
| payment-service   | PostgreSQL payment_db |
| shipping-service  | PostgreSQL shipping_db|
| ai-service        | model_best.pth        |
| chatbot-service   | Neo4j KB Graph        |
────────────────────────────────────────────
      ↓
Redis / RabbitMQ / Neo4j / PostgreSQL
```

---

## 5. Danh sách service và trách nhiệm

## 5.1 user-service

### Chức năng

- Đăng ký tài khoản
- Đăng nhập
- Đăng xuất
- Xác thực JWT
- Quản lý profile user
- Quản lý địa chỉ giao hàng
- Phân quyền user/admin

### Database chính

PostgreSQL: `user_db`

### Bảng đề xuất

```text
users
user_profiles
user_addresses
user_roles
refresh_tokens
```

### API đề xuất

```http
POST /api/users/register/
POST /api/users/login/
POST /api/users/logout/
GET  /api/users/me/
PUT  /api/users/me/
GET  /api/users/addresses/
POST /api/users/addresses/
PUT  /api/users/addresses/{id}/
DELETE /api/users/addresses/{id}/
```

### Yêu cầu bảo mật

- Mật khẩu phải hash bằng Django password hasher
- Sử dụng JWT access token và refresh token
- Không trả password/hash ra response
- Validate email, phone number

---

## 5.2 product-service

### Chức năng

- Quản lý sản phẩm
- Quản lý danh mục
- Tìm kiếm sản phẩm
- Lọc theo category, price, brand
- Hiển thị sản phẩm nổi bật
- Hiển thị sản phẩm gợi ý
- Quản lý tồn kho cơ bản

### Database chính

PostgreSQL: `product_db`

### Bảng đề xuất

```text
products
categories
product_images
product_variants
product_inventory
product_reviews
```

### API đề xuất

```http
GET  /api/products/
GET  /api/products/{id}/
GET  /api/products/search/?q=keyword
GET  /api/products/categories/
POST /api/products/             # admin
PUT  /api/products/{id}/         # admin
DELETE /api/products/{id}/       # admin
GET  /api/products/recommendations/?user_id={user_id}
```

### Yêu cầu đặc biệt

- Mỗi lần user xem hoặc click sản phẩm, frontend/backend cần ghi nhận behavior.
- Có thể gửi behavior event sang `ai-service` hoặc `behavior-service`.
- Nên cache danh sách sản phẩm bằng Redis.

---

## 5.3 cart-service

### Chức năng

- Tạo giỏ hàng cho user
- Thêm sản phẩm vào giỏ hàng
- Cập nhật số lượng sản phẩm
- Xóa sản phẩm khỏi giỏ hàng
- Xem giỏ hàng
- Tính tổng tiền tạm thời

### Database chính

PostgreSQL: `cart_db`

### Bảng đề xuất

```text
carts
cart_items
```

### API đề xuất

```http
GET  /api/cart/{user_id}/
POST /api/cart/{user_id}/items/
PUT  /api/cart/{user_id}/items/{item_id}/
DELETE /api/cart/{user_id}/items/{item_id}/
DELETE /api/cart/{user_id}/clear/
```

### Yêu cầu đặc biệt

- Khi user thêm sản phẩm vào giỏ hàng, lưu action `add_to_cart` vào behavior log.
- Trước khi thêm vào giỏ hàng, cần kiểm tra sản phẩm còn tồn kho thông qua `product-service`.
- Không tự ý giảm tồn kho tại cart-service. Việc giảm tồn kho nên xử lý khi order được xác nhận.

---

## 5.4 order-service

### Chức năng

- Tạo đơn hàng từ giỏ hàng
- Quản lý trạng thái đơn hàng
- Xem lịch sử đơn hàng
- Hủy đơn hàng
- Gửi event sang payment-service
- Gửi event sang shipping-service sau khi thanh toán thành công

### Database chính

PostgreSQL: `order_db`

### Bảng đề xuất

```text
orders
order_items
order_status_history
```

### Trạng thái đơn hàng

```text
PENDING
CONFIRMED
PAID
PACKING
SHIPPED
DELIVERED
CANCELLED
FAILED
```

### API đề xuất

```http
POST /api/orders/
GET  /api/orders/{id}/
GET  /api/orders/user/{user_id}/
PUT  /api/orders/{id}/cancel/
PUT  /api/orders/{id}/status/
```

### Yêu cầu đặc biệt

- Khi tạo order, cần lấy dữ liệu cart từ `cart-service`.
- Cần kiểm tra giá sản phẩm tại thời điểm đặt hàng.
- Cần lưu snapshot sản phẩm trong `order_items`, bao gồm name, price, quantity.
- Không phụ thuộc hoàn toàn vào dữ liệu product-service sau khi order đã tạo.

---

## 5.5 payment-service

### Chức năng

- Tạo payment transaction
- Xử lý thanh toán COD hoặc online payment
- Cập nhật trạng thái thanh toán
- Webhook từ cổng thanh toán
- Gửi event payment thành công/thất bại

### Database chính

PostgreSQL: `payment_db`

### Bảng đề xuất

```text
payments
payment_transactions
payment_logs
```

### Trạng thái payment

```text
PENDING
PROCESSING
SUCCESS
FAILED
REFUNDED
```

### API đề xuất

```http
POST /api/payments/create/
GET  /api/payments/{id}/
POST /api/payments/webhook/
PUT  /api/payments/{id}/confirm-cod/
```

### Cổng thanh toán đề xuất

Có thể chọn một trong các cách:

- COD cho bản demo đơn giản
- VNPay
- Momo
- Stripe sandbox

Với đồ án, có thể triển khai COD trước, sau đó bổ sung payment online nếu còn thời gian.

---

## 5.6 shipping-service

### Chức năng

- Tạo thông tin vận chuyển
- Tính phí vận chuyển
- Theo dõi trạng thái giao hàng
- Cập nhật trạng thái shipping

### Database chính

PostgreSQL: `shipping_db`

### Bảng đề xuất

```text
shipments
shipping_addresses
shipping_status_history
```

### Trạng thái shipping

```text
CREATED
PICKING
IN_TRANSIT
DELIVERED
RETURNED
FAILED
```

### API đề xuất

```http
POST /api/shipping/create/
GET  /api/shipping/{order_id}/
PUT  /api/shipping/{id}/status/
GET  /api/shipping/fee/?province=&district=&ward=
```

---

## 5.7 ai-service

### Chức năng

- Sinh file `data_user500.csv`
- Train 3 model: RNN, LSTM, BiLSTM
- Đánh giá model bằng accuracy, precision, recall, F1-score
- Vẽ biểu đồ loss/accuracy
- Chọn model tốt nhất và lưu thành `model_best.pth`
- Dự đoán hành vi tiếp theo của user
- Gợi ý sản phẩm dựa trên lịch sử hành vi

### Công nghệ

- Python
- Django REST Framework hoặc FastAPI
- PyTorch
- Pandas
- Scikit-learn
- Matplotlib
- Joblib hoặc Pickle

### File cần có

```text
ai-service/
├── data/
│   └── data_user500.csv
├── models/
│   ├── rnn_model.pth
│   ├── lstm_model.pth
│   ├── bilstm_model.pth
│   └── model_best.pth
├── reports/
│   ├── training_accuracy.png
│   ├── training_loss.png
│   ├── confusion_matrix.png
│   └── model_comparison.png
├── src/
│   ├── generate_data.py
│   ├── train_rnn.py
│   ├── train_lstm.py
│   ├── train_bilstm.py
│   ├── evaluate.py
│   └── predict.py
```

### API đề xuất

```http
POST /api/ai/generate-data/
POST /api/ai/train/
GET  /api/ai/evaluate/
POST /api/ai/predict-action/
GET  /api/ai/recommendations/{user_id}/
```

### Input API dự đoán

```json
{
  "user_id": "U001",
  "actions": ["view", "click", "view"]
}
```

### Output API dự đoán

```json
{
  "user_id": "U001",
  "predicted_next_action": "add_to_cart",
  "confidence": 0.87
}
```

---

## 5.8 chatbot-service

### Chức năng

- Chat với user trên giao diện web
- Trả lời câu hỏi dựa trên dữ liệu graph Neo4j
- Truy vấn sản phẩm user đã xem/click/thêm vào giỏ
- Gợi ý sản phẩm theo hành vi
- Hỗ trợ hỏi về đơn hàng, giỏ hàng, sản phẩm nếu tích hợp thêm API từ các service khác

### Công nghệ

- Django REST Framework hoặc FastAPI
- Neo4j Python Driver
- LangChain hoặc LlamaIndex
- OpenAI API, Gemini API hoặc Ollama

### API đề xuất

```http
POST /api/chat/
GET  /api/chat/history/{user_id}/
```

### Input API chat

```json
{
  "user_id": "U001",
  "message": "Tôi đã thêm sản phẩm nào vào giỏ hàng?"
}
```

### Output API chat

```json
{
  "answer": "Bạn đã thêm Áo thun nam và Tai nghe Bluetooth vào giỏ hàng.",
  "source": "Neo4j KB Graph"
}
```

---

## 5.9 behavior-service

Service này không bắt buộc trong danh sách ban đầu, nhưng nên bổ sung để hệ thống rõ ràng hơn.

### Chức năng

- Lưu hành vi người dùng
- Ghi nhận các action: `view`, `click`, `search`, `add_to_cart`, `purchase`
- Gửi dữ liệu sang Neo4j
- Gửi dữ liệu sang AI model
- Export dữ liệu thành `data_user500.csv`

### Database chính

PostgreSQL: `behavior_db`

### Bảng đề xuất

```text
user_behaviors
search_logs
```

### API đề xuất

```http
POST /api/behaviors/log/
GET  /api/behaviors/user/{user_id}/
GET  /api/behaviors/export-csv/
```

### Input log behavior

```json
{
  "user_id": "U001",
  "product_id": "P023",
  "action": "click",
  "timestamp": "2026-05-18T10:30:00"
}
```

---

## 6. Yêu cầu dữ liệu hành vi người dùng

### File bắt buộc

```text
data_user500.csv
```

### Số lượng dữ liệu

- 500 user
- Mỗi user có ít nhất 8 behavior
- Tổng tối thiểu: 4000 dòng

### Các cột bắt buộc

```csv
user_id,product_id,action,timestamp
```

### Các cột nên bổ sung

```csv
category,price,product_name,session_id
```

### Action bắt buộc

```text
view
click
add_to_cart
```

### Action đề xuất bổ sung

```text
search
purchase
remove_from_cart
```

---

## 7. Yêu cầu Knowledge Base Graph với Neo4j

### Node cần có

```text
User
Product
Category
Order
SearchKeyword
```

### Relationship cần có

```text
(User)-[:VIEWED]->(Product)
(User)-[:CLICKED]->(Product)
(User)-[:ADDED_TO_CART]->(Product)
(User)-[:PURCHASED]->(Product)
(User)-[:SEARCHED]->(SearchKeyword)
(Product)-[:BELONGS_TO]->(Category)
(Order)-[:CONTAINS]->(Product)
(User)-[:PLACED]->(Order)
```

### Cypher ví dụ

```cypher
MERGE (u:User {user_id: "U001"})
MERGE (p:Product {product_id: "P023"})
MERGE (u)-[:CLICKED {timestamp: "2026-05-18T10:30:00"}]->(p)
```

### Query gợi ý sản phẩm

```cypher
MATCH (u:User {user_id: $user_id})-[:CLICKED|VIEWED|ADDED_TO_CART]->(p:Product)-[:BELONGS_TO]->(c:Category)<-[:BELONGS_TO]-(rec:Product)
WHERE NOT (u)-[:PURCHASED]->(rec)
RETURN rec.product_id, rec.name, rec.price, count(*) AS score
ORDER BY score DESC
LIMIT 10
```

---

## 8. Yêu cầu frontend React

### Trang cần có

```text
Home Page
Product List Page
Product Detail Page
Cart Page
Checkout Page
Order History Page
Login Page
Register Page
Profile Page
Admin Product Management Page
Chatbot Page hoặc Chat Widget
```

### Chức năng bắt buộc

- Hiển thị danh sách sản phẩm
- Tìm kiếm sản phẩm
- Lọc sản phẩm theo danh mục
- Xem chi tiết sản phẩm
- Thêm sản phẩm vào giỏ hàng
- Cập nhật giỏ hàng
- Đặt hàng
- Thanh toán COD hoặc online
- Xem trạng thái giao hàng
- Chat với hệ thống
- Hiển thị sản phẩm gợi ý

### Ghi nhận behavior từ frontend

Khi user thực hiện hành động, frontend cần gọi API lưu behavior.

Ví dụ:

```javascript
await axios.post('/api/behaviors/log/', {
  user_id: currentUser.id,
  product_id: product.id,
  action: 'click',
  timestamp: new Date().toISOString()
});
```

Các hành động cần log:

```text
view product detail
click product
search product
add to cart
purchase product
```

---

## 9. Authentication và Authorization

### Cơ chế xác thực

- JWT Authentication
- Access token ngắn hạn
- Refresh token dài hạn

### Role

```text
USER
ADMIN
STAFF
```

### Quyền hạn

User thường:

- Xem sản phẩm
- Thêm giỏ hàng
- Đặt hàng
- Thanh toán
- Xem lịch sử đơn hàng
- Chat với chatbot

Admin:

- Quản lý sản phẩm
- Quản lý danh mục
- Xem danh sách order
- Cập nhật trạng thái order
- Xem dashboard thống kê
- Train lại model nếu cần

---

## 10. Luồng nghiệp vụ chính

## 10.1 Luồng xem và thêm sản phẩm vào giỏ hàng

```text
User mở Product Detail Page
        ↓
Frontend gọi product-service lấy chi tiết sản phẩm
        ↓
Frontend gọi behavior-service lưu action view
        ↓
User click Add to Cart
        ↓
Frontend gọi cart-service
        ↓
cart-service kiểm tra tồn kho từ product-service
        ↓
cart-service thêm item vào cart
        ↓
behavior-service lưu action add_to_cart
        ↓
Neo4j cập nhật relationship ADDED_TO_CART
```

## 10.2 Luồng đặt hàng

```text
User checkout
        ↓
Frontend gọi order-service tạo order
        ↓
order-service lấy cart từ cart-service
        ↓
order-service kiểm tra sản phẩm từ product-service
        ↓
order-service tạo order trạng thái PENDING
        ↓
order-service gửi event sang payment-service
        ↓
payment-service xử lý thanh toán
        ↓
Nếu payment SUCCESS
        ↓
order-service cập nhật trạng thái PAID
        ↓
shipping-service tạo shipment
        ↓
cart-service clear cart
```

## 10.3 Luồng chatbot RAG

```text
User gửi câu hỏi
        ↓
frontend gọi chatbot-service
        ↓
chatbot-service phân tích intent
        ↓
chatbot-service tạo Cypher query
        ↓
Neo4j trả kết quả
        ↓
LLM tạo câu trả lời tự nhiên
        ↓
frontend hiển thị trong chat widget
```

## 10.4 Luồng gợi ý sản phẩm

```text
User truy cập trang chủ hoặc product detail
        ↓
frontend gọi product-service hoặc ai-service lấy recommendation
        ↓
ai-service lấy lịch sử hành vi user
        ↓
model_best.pth dự đoán hành vi / sản phẩm phù hợp
        ↓
Neo4j bổ sung recommendation theo quan hệ
        ↓
frontend hiển thị danh sách sản phẩm gợi ý
```

---

## 11. Yêu cầu API Gateway

### Route đề xuất

```text
/api/users/*       → user-service
/api/products/*    → product-service
/api/cart/*        → cart-service
/api/orders/*      → order-service
/api/payments/*    → payment-service
/api/shipping/*    → shipping-service
/api/behaviors/*   → behavior-service
/api/ai/*          → ai-service
/api/chat/*        → chatbot-service
```

### Yêu cầu

- Forward request đến service tương ứng
- Verify JWT token trước khi request vào service nội bộ
- Ghi log request/response cơ bản
- Cấu hình CORS cho React frontend

---

## 12. Yêu cầu bảo mật

- Sử dụng HTTPS khi deploy thật
- Không lưu password dạng plain text
- Hash password bằng Django built-in hasher
- Sử dụng JWT cho authentication
- Validate input ở tất cả API
- Chống SQL Injection bằng Django ORM
- Cấu hình CORS rõ ràng, không để `*` ở production
- Không commit `.env` lên GitHub
- Tách secret key, database password, API key vào environment variables
- Phân quyền admin/user rõ ràng
- Log lỗi nhưng không trả stack trace cho client ở production

---

## 13. Yêu cầu Docker và triển khai

### Mỗi service nên có Dockerfile riêng

Ví dụ:

```text
user-service/Dockerfile
product-service/Dockerfile
cart-service/Dockerfile
order-service/Dockerfile
payment-service/Dockerfile
shipping-service/Dockerfile
ai-service/Dockerfile
chatbot-service/Dockerfile
```

### Dùng Docker Compose cho môi trường dev

Các container cần có:

```text
frontend
api-gateway
user-service
product-service
cart-service
order-service
payment-service
shipping-service
behavior-service
ai-service
chatbot-service
postgres-user
postgres-product
postgres-cart
postgres-order
postgres-payment
postgres-shipping
postgres-behavior
redis
rabbitmq
neo4j
```

---

## 14. Cấu trúc thư mục đề xuất

```text
ecommerce-microservices/
│
├── frontend/
│   └── react-app/
│
├── api-gateway/
│
├── services/
│   ├── user-service/
│   ├── product-service/
│   ├── cart-service/
│   ├── order-service/
│   ├── payment-service/
│   ├── shipping-service/
│   ├── behavior-service/
│   ├── ai-service/
│   └── chatbot-service/
│
├── infrastructure/
│   ├── nginx/
│   ├── postgres/
│   ├── redis/
│   ├── rabbitmq/
│   └── neo4j/
│
├── docker-compose.yml
├── .env.example
└── README.md
```

---

## 15. Environment variables cần có

```env
DJANGO_SECRET_KEY=
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1

POSTGRES_DB=
POSTGRES_USER=
POSTGRES_PASSWORD=
POSTGRES_HOST=
POSTGRES_PORT=5432

REDIS_HOST=redis
REDIS_PORT=6379

RABBITMQ_HOST=rabbitmq
RABBITMQ_USER=guest
RABBITMQ_PASSWORD=guest

NEO4J_URI=bolt://neo4j:7687
NEO4J_USERNAME=neo4j
NEO4J_PASSWORD=password

JWT_SECRET_KEY=

OPENAI_API_KEY=
GEMINI_API_KEY=
```

---

## 16. Yêu cầu testing

### Backend testing

- Unit test cho từng service
- API test cho các endpoint chính
- Integration test giữa các service
- Test authentication và authorization

### Các test case quan trọng

```text
User đăng ký thành công
User đăng nhập thành công
User thêm sản phẩm vào giỏ hàng
User cập nhật số lượng sản phẩm trong giỏ
User checkout thành công
Order được tạo đúng dữ liệu
Payment cập nhật trạng thái thành công
Shipping được tạo sau khi payment success
Behavior được lưu khi user click/search/add_to_cart
AI model trả prediction hợp lệ
Chatbot trả lời dựa trên Neo4j
```

---

## 17. Yêu cầu logging và monitoring

### Logging

Mỗi service cần log:

- Request API
- Response status code
- Lỗi exception
- Event gửi/nhận qua message broker
- Payment status
- Order status
- AI prediction request
- Chatbot query

### Monitoring đề xuất

- Django logging
- Prometheus + Grafana nếu có thời gian
- Sentry để tracking lỗi nếu deploy thật

---

## 18. Yêu cầu báo cáo và minh chứng kết quả

Cần chuẩn bị các minh chứng sau:

### Data

- File `data_user500.csv`
- Ảnh chụp dữ liệu có 500 user và tối thiểu 4000 dòng behavior

### ML model

- Code train RNN, LSTM, BiLSTM
- Kết quả đánh giá 3 model
- Biểu đồ loss/accuracy
- Confusion matrix
- File `model_best.pth`
- Giải thích vì sao chọn model tốt nhất

### Neo4j

- Ảnh chụp graph trong Neo4j Browser
- Cypher query tạo node/relationship
- Cypher query truy vấn recommendation

### RAG Chatbot

- Giao diện chatbot trên web
- Ví dụ user hỏi và chatbot trả lời
- Minh chứng chatbot dùng dữ liệu từ Neo4j

### E-commerce Web

- Trang danh sách sản phẩm
- Trang chi tiết sản phẩm
- Giỏ hàng
- Checkout
- Order history
- Chatbot
- Sản phẩm gợi ý

---

## 19. Thứ tự implement đề xuất

```text
Bước 1: Chuẩn hóa cấu trúc microservices
Bước 2: Cấu hình PostgreSQL cho từng service
Bước 3: Implement user-service authentication
Bước 4: Implement product-service
Bước 5: Implement cart-service
Bước 6: Implement order-service
Bước 7: Implement payment-service bản COD đơn giản
Bước 8: Implement shipping-service
Bước 9: Implement frontend React các trang chính
Bước 10: Implement behavior logging
Bước 11: Sinh data_user500.csv
Bước 12: Train RNN, LSTM, BiLSTM bằng PyTorch
Bước 13: Lưu model_best.pth
Bước 14: Xây Neo4j KB Graph
Bước 15: Implement chatbot-service RAG
Bước 16: Tích hợp recommendation vào frontend
Bước 17: Viết test và hoàn thiện báo cáo
```

---

## 20. Mức độ ưu tiên khi làm đồ án

### Bắt buộc hoàn thành trước

```text
user-service
product-service
cart-service
order-service
frontend React cơ bản
data_user500.csv
RNN/LSTM/BiLSTM training
model_best.pth
Neo4j KB Graph
Chatbot RAG cơ bản
```

### Làm sau nếu còn thời gian

```text
payment online
shipping tracking nâng cao
admin dashboard nâng cao
monitoring Prometheus/Grafana
CI/CD
Kubernetes
```

---

## 21. Kết luận

Hệ thống hoàn chỉnh cần đảm bảo 3 nhóm yêu cầu chính:

1. **E-commerce microservices**: user, product, cart, order, payment, shipping.
2. **AI behavior prediction**: sinh dữ liệu, train RNN/LSTM/BiLSTM, lưu `model_best.pth`.
3. **Knowledge Graph + RAG chatbot**: xây Neo4j graph từ behavior và cho phép user chat trực tiếp trên web.

Kiến trúc đề xuất phù hợp với yêu cầu bắt buộc:

```text
Backend: Django
Database: PostgreSQL
Frontend: React
Architecture: Microservices
AI: PyTorch
Graph DB: Neo4j
Cache: Redis
Message Broker: RabbitMQ
Deployment: Docker Compose
```
