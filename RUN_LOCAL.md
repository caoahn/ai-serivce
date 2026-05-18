# Huong dan chay local

File nay huong dan chay du an tren may local hien tai:

- Backend: Django REST API
- Frontend: React + Vite
- Database: PostgreSQL local
- Redis: Docker
- Neo4j: Docker, dung cho Knowledge Graph chatbot
- AI artifacts: `ai_artifacts/`

## 1. Yeu cau truoc khi chay

Can cai san:

- Python 3.12 hoac Python 3.x
- Node.js + npm
- Docker Desktop
- PostgreSQL local

PostgreSQL dang dung cau hinh:

```text
host: 127.0.0.1
port: 5432
database: outreach
user: postgres
password: Admin1234
```

## 2. Tao file `.env`

O thu muc goc du an `D:\a-que`, copy `.env.example` thanh `.env`.

PowerShell:

```powershell
Copy-Item .env.example .env
```

Noi dung chinh can co:

```env
DJANGO_SECRET_KEY=django-insecure-local-dev-key
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1

POSTGRES_HOST=127.0.0.1
POSTGRES_PORT=5432
POSTGRES_DB=outreach
POSTGRES_USER=postgres
POSTGRES_PASSWORD=Admin1234

REDIS_HOST=127.0.0.1
REDIS_PORT=6379

JWT_SECRET_KEY=local-jwt-secret
NEO4J_URI=bolt://127.0.0.1:7687
NEO4J_USERNAME=neo4j
NEO4J_PASSWORD=password
NEO4J_DATABASE=neo4j
```

## 3. Chay Redis bang Docker

```powershell
docker run -d --name outreach-redis -p 6379:6379 redis:7-alpine
```

Neu container da ton tai:

```powershell
docker start outreach-redis
```

Kiem tra Redis:

```powershell
docker ps
```

## 4. Chay Neo4j bang Docker

```powershell
docker run -d --name outreach-neo4j -p 7474:7474 -p 7687:7687 -e NEO4J_AUTH=neo4j/password neo4j:5-community
```

Neu container da ton tai:

```powershell
docker start outreach-neo4j
```

Mo Neo4j Browser:

```text
http://127.0.0.1:7474
```

Dang nhap:

```text
username: neo4j
password: password
```

## 5. Cai dependencies backend

Tai thu muc goc `D:\a-que`:

```powershell
python -m pip install -r requirements.txt
```

Neu ban dung Python 3.12:

```powershell
py -3.12 -m pip install -r requirements.txt
```

## 6. Chay migrate va seed data

```powershell
python manage.py migrate
python manage.py seed_demo
```

Neu dung Python 3.12:

```powershell
py -3.12 manage.py migrate
py -3.12 manage.py seed_demo
```

Tai khoan demo:

```text
user: demo
password: Demo1234!

user: admin
password: Admin1234!
```

Dang nhap bang `admin` thi frontend moi hien muc AI.

## 7. Chay backend

```powershell
python manage.py runserver 127.0.0.1:8000
```

Hoac:

```powershell
py -3.12 manage.py runserver 127.0.0.1:8000
```

Backend API:

```text
http://127.0.0.1:8000
```

Kiem tra nhanh:

```powershell
curl http://127.0.0.1:8000/api/health/
```

## 8. Chay frontend

Mo terminal moi:

```powershell
cd frontend/react-app
npm install
npm run dev
```

Frontend thuong chay o:

```text
http://127.0.0.1:5173
```

Neu port `5173` ban, Vite co the tu chuyen sang:

```text
http://127.0.0.1:5174
```

## 9. Generate data AI

Tai thu muc goc `D:\a-que`:

```powershell
py -3.12 manage.py generate_ai_data --users 500 --min-behaviors 12
```

Generate them 2 dataset da dang:

```powershell
py -3.12 manage.py generate_ai_data_variants --users 500 --min-behaviors 12
```

File data nam o:

```text
ai_artifacts/data/data_user500.csv
ai_artifacts/data/data_user500_price_sensitive.csv
ai_artifacts/data/data_user500_loyal_intent.csv
```

## 10. Train model AI

Cai dependencies AI:

```powershell
py -3.12 -m pip install -r requirements-ai.txt
```

Train voi dataset mac dinh:

```powershell
py -3.12 manage.py train_ai_models --epochs 10 --sequence-length 7
```

Train voi dataset price-sensitive:

```powershell
py -3.12 manage.py train_ai_models --epochs 10 --sequence-length 7 --csv-path ai_artifacts/data/data_user500_price_sensitive.csv
```

Train voi dataset loyal-intent:

```powershell
py -3.12 manage.py train_ai_models --epochs 10 --sequence-length 7 --csv-path ai_artifacts/data/data_user500_loyal_intent.csv
```

Ket qua train nam o:

```text
ai_artifacts/models/model_best.pth
ai_artifacts/reports/model_comparison.json
ai_artifacts/reports/training_accuracy.png
ai_artifacts/reports/training_loss.png
ai_artifacts/reports/confusion_matrix.png
ai_artifacts/reports/model_comparison.png
```

## 11. Sync Neo4j Knowledge Graph

Dam bao Neo4j dang chay, sau do:

```powershell
py -3.12 manage.py sync_neo4j_graph --reset
```

Kiem tra graph status:

```powershell
curl http://127.0.0.1:8000/api/chat/graph/status/
```

## 12. Thu chatbot

Frontend co bong bong chat o goc man hinh.

Co the hoi cac cau nhu:

```text
Cho toi san pham gia cao nhat
Goi y san pham phu hop cho toi
Toi muon mua balo
San pham nao dang noi bat?
```

## 13. Lenh kiem tra nhanh

Kiem tra Django:

```powershell
py -3.12 manage.py check
```

Kiem tra backend:

```powershell
curl http://127.0.0.1:8000/api/health/
```

Kiem tra frontend build:

```powershell
cd frontend/react-app
npm run build
```

## 14. Loi thuong gap

### Loi CORS khi login

Dam bao backend dang chay o:

```text
http://127.0.0.1:8000
```

Va frontend dang goi dung API base URL:

```text
http://127.0.0.1:8000/api
```

### Khong thay muc AI tren giao dien

Ban can dang nhap bang tai khoan admin:

```text
admin / Admin1234!
```

### Redis container da ton tai

Dung lenh:

```powershell
docker start outreach-redis
```

### Neo4j container da ton tai

Dung lenh:

```powershell
docker start outreach-neo4j
```

