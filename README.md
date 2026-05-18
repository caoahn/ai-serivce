# Local E-commerce Microservices MVP

This repo currently runs as a local Django modular backend so the business flows can be tested quickly before splitting each module into Dockerized services.

## Services Implemented

- `users`: register, login JWT, profile, addresses
- `products`: categories, products, inventory, search, recommendations
- `carts`: cart CRUD and stock checks
- `orders`: checkout from cart, order snapshots, status history
- `payments`: COD payment transaction and confirmation
- `shipping`: shipment creation, status, fee estimate
- `behaviors`: behavior logging and CSV export
- `ai_service`: generate `data_user500.csv`, train RNN/LSTM/BiLSTM, evaluate, predict next action
- `chatbot`: rule-based local KB chatbot for cart/order/recommendations

## Local Setup

PostgreSQL is expected to exist locally:

```text
host: 127.0.0.1
port: 5432
database: outreach
user: postgres
password: Admin1234
```

Start Redis with Docker:

```powershell
docker run -d --name outreach-redis -p 6379:6379 redis:7-alpine
```

Start Neo4j with Docker:

```powershell
docker run -d --name outreach-neo4j -p 7474:7474 -p 7687:7687 -e NEO4J_AUTH=neo4j/password neo4j:5-community
```

Neo4j Browser:

```text
http://127.0.0.1:7474
neo4j / password
```

Run backend:

```powershell
python manage.py migrate
python manage.py seed_demo
python manage.py runserver 127.0.0.1:8000
```

Run frontend:

```powershell
cd frontend/react-app
npm install
npm run dev
```

Frontend URL:

```text
http://127.0.0.1:5173
```

## AI Training

The default backend currently runs on Python 3.14, while PyTorch is usually easier to install on Python 3.12. This machine has Python 3.12 available, so use it for AI dependencies:

```powershell
py -3.12 -m pip install -r requirements-ai.txt
py -3.12 manage.py generate_ai_data --users 500 --min-behaviors 12
py -3.12 manage.py train_ai_models --epochs 10 --sequence-length 7
```

Sync Neo4j Knowledge Graph:

```powershell
py -3.12 manage.py sync_neo4j_graph --reset
```

Training outputs:

```text
ai_artifacts/data/data_user500.csv
ai_artifacts/models/rnn_model.pth
ai_artifacts/models/lstm_model.pth
ai_artifacts/models/bilstm_model.pth
ai_artifacts/models/model_best.pth
ai_artifacts/reports/training_accuracy.png
ai_artifacts/reports/training_loss.png
ai_artifacts/reports/confusion_matrix.png
ai_artifacts/reports/model_comparison.png
```

Demo accounts:

```text
demo / Demo1234!
admin / Admin1234!
```

## Useful Endpoints

```http
GET  /api/health/
POST /api/users/register/
POST /api/users/login/
GET  /api/products/
GET  /api/products/search/?q=keyword
GET  /api/products/recommendations/?user_id=1
GET  /api/cart/1/
POST /api/cart/1/items/
POST /api/orders/
PUT  /api/payments/{id}/confirm-cod/
POST /api/behaviors/log/
GET  /api/behaviors/export-csv/
POST /api/ai/generate-data/
POST /api/ai/train/
POST /api/chat/
GET  /api/chat/graph/status/
POST /api/chat/graph/sync/
GET  /api/chat/graph/recommendations/1/
```
