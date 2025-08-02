# FastAPI 应用示例

这是一个完整的 FastAPI 应用示例，展示如何使用基于 `.env` 的多环境配置管理。

## 特性

- ✅ 基于环境变量的配置管理
- ✅ 多环境支持（开发/测试/生产）
- ✅ 自动生成 API 文档（Swagger/ReDoc）
- ✅ 数据库集成（SQLAlchemy + Alembic）
- ✅ Redis 缓存
- ✅ JWT 认证
- ✅ 请求验证（Pydantic）
- ✅ 异步支持
- ✅ 中间件
- ✅ 依赖注入
- ✅ 后台任务
- ✅ WebSocket 支持
- ✅ Docker 部署

## 快速开始

### 1. 初始化项目

```bash
# 使用初始化脚本
./init_project.sh MyFastAPI fastapi

# 或手动初始化
cp -r docs/init/examples/fastapi_app/* .
```

### 2. 安装依赖

```bash
# 创建虚拟环境
python -m venv venv
source venv/bin/activate

# 安装依赖
pip install -r requirements.txt
```

### 3. 配置环境

```bash
# 复制配置模板
cp .env.example .env

# 编辑配置
vim .env
```

### 4. 启动应用

```bash
# 开发环境（支持热重载）
uvicorn app:app --host 0.0.0.0 --port 8000 --reload

# 生产环境
uvicorn app:app --host 0.0.0.0 --port 8000 --workers 4
```

## 项目结构

```
fastapi_app/
├── app.py                  # 主应用文件
├── config.py              # 配置管理
├── requirements.txt       # 依赖包
├── models.py              # 数据模型
├── schemas.py             # Pydantic 模式
├── crud.py                # 数据库操作
├── auth.py                # 认证模块
├── dependencies.py        # 依赖注入
├── api/                   # API 路由
│   ├── __init__.py
│   ├── v1/
│   │   ├── __init__.py
│   │   ├── auth.py
│   │   ├── users.py
│   │   └── health.py
├── core/                  # 核心模块
│   ├── __init__.py
│   ├── database.py
│   ├── cache.py
│   └── security.py
├── utils/                 # 工具函数
├── tests/                 # 测试文件
├── alembic/               # 数据库迁移
├── .env.example          # 配置模板
└── docker-compose.yml    # Docker 配置
```

## API 文档

启动应用后访问：

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc
- **OpenAPI JSON**: http://localhost:8000/openapi.json

## API 端点

### 认证
- `POST /api/v1/auth/register` - 用户注册
- `POST /api/v1/auth/login` - 用户登录
- `POST /api/v1/auth/refresh` - 刷新令牌

### 用户管理
- `GET /api/v1/users/` - 获取用户列表
- `GET /api/v1/users/{user_id}` - 获取用户详情
- `PUT /api/v1/users/{user_id}` - 更新用户信息
- `DELETE /api/v1/users/{user_id}` - 删除用户

### 健康检查
- `GET /health` - 应用健康状态
- `GET /health/db` - 数据库连接状态
- `GET /health/redis` - Redis 连接状态

### WebSocket
- `WS /ws/{client_id}` - WebSocket 连接

## 数据模型和验证

### Pydantic 模式

```python
from pydantic import BaseModel, EmailStr
from typing import Optional
from datetime import datetime

class UserCreate(BaseModel):
    username: str
    email: EmailStr
    password: str

class UserResponse(BaseModel):
    id: int
    username: str
    email: str
    active: bool
    created_at: datetime
    
    class Config:
        from_attributes = True
```

### 请求验证

```python
@app.post("/api/v1/users/", response_model=UserResponse)
async def create_user(user: UserCreate, db: Session = Depends(get_db)):
    # 自动验证请求数据
    return await crud.create_user(db, user)
```

## 异步数据库操作

### 配置异步数据库

```python
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker

engine = create_async_engine(
    config.get_async_database_url(),
    echo=config.APP_DEBUG
)

AsyncSessionLocal = sessionmaker(
    engine, class_=AsyncSession, expire_on_commit=False
)
```

### 异步 CRUD 操作

```python
async def get_user(db: AsyncSession, user_id: int):
    result = await db.execute(
        select(User).where(User.id == user_id)
    )
    return result.scalar_one_or_none()

async def create_user(db: AsyncSession, user: UserCreate):
    db_user = User(**user.dict())
    db.add(db_user)
    await db.commit()
    await db.refresh(db_user)
    return db_user
```

## 中间件

### 自定义中间件

```python
from fastapi import Request
from starlette.middleware.base import BaseHTTPMiddleware
import time

class ProcessTimeMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        start_time = time.time()
        response = await call_next(request)
        process_time = time.time() - start_time
        response.headers["X-Process-Time"] = str(process_time)
        return response

app.add_middleware(ProcessTimeMiddleware)
```

### CORS 中间件

```python
from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 生产环境应该指定具体域名
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

## 依赖注入

### 数据库依赖

```python
from fastapi import Depends
from sqlalchemy.orm import Session

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
```

### 认证依赖

```python
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer

security = HTTPBearer()

async def get_current_user(
    token: str = Depends(security),
    db: Session = Depends(get_db)
):
    user = await verify_token(token.credentials, db)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication credentials"
        )
    return user
```

## 后台任务

### 异步后台任务

```python
from fastapi import BackgroundTasks

async def send_email(email: str, message: str):
    # 发送邮件的异步操作
    await email_service.send(email, message)

@app.post("/send-email/")
async def send_email_endpoint(
    email: str,
    background_tasks: BackgroundTasks
):
    background_tasks.add_task(send_email, email, "Welcome!")
    return {"message": "Email sent in background"}
```

### Celery 集成

```python
from celery import Celery

celery_app = Celery(
    "worker",
    broker=config.get_redis_url(),
    backend=config.get_redis_url()
)

@celery_app.task
def process_data(data):
    # 处理数据的长时间任务
    return result
```

## WebSocket

### WebSocket 连接管理

```python
from fastapi import WebSocket, WebSocketDisconnect
from typing import List

class ConnectionManager:
    def __init__(self):
        self.active_connections: List[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)

    def disconnect(self, websocket: WebSocket):
        self.active_connections.remove(websocket)

    async def broadcast(self, message: str):
        for connection in self.active_connections:
            await connection.send_text(message)

manager = ConnectionManager()

@app.websocket("/ws/{client_id}")
async def websocket_endpoint(websocket: WebSocket, client_id: int):
    await manager.connect(websocket)
    try:
        while True:
            data = await websocket.receive_text()
            await manager.broadcast(f"Client {client_id}: {data}")
    except WebSocketDisconnect:
        manager.disconnect(websocket)
```

## 缓存

### Redis 缓存装饰器

```python
import asyncio
import json
from functools import wraps

def cache(expire: int = 300):
    def decorator(func):
        @wraps(func)
        async def wrapper(*args, **kwargs):
            cache_key = f"{func.__name__}:{hash(str(args) + str(kwargs))}"
            
            # 尝试从缓存获取
            cached = await redis_client.get(cache_key)
            if cached:
                return json.loads(cached)
            
            # 执行函数并缓存结果
            result = await func(*args, **kwargs)
            await redis_client.setex(
                cache_key, expire, json.dumps(result, default=str)
            )
            return result
        return wrapper
    return decorator

@cache(expire=600)
async def get_user_profile(user_id: int):
    # 获取用户资料的耗时操作
    return user_data
```

## 测试

### 异步测试

```python
import pytest
from httpx import AsyncClient
from app import app

@pytest.mark.asyncio
async def test_create_user():
    async with AsyncClient(app=app, base_url="http://test") as ac:
        response = await ac.post(
            "/api/v1/users/",
            json={
                "username": "testuser",
                "email": "test@example.com",
                "password": "testpass123"
            }
        )
    assert response.status_code == 201
    data = response.json()
    assert data["username"] == "testuser"
```

### 数据库测试

```python
@pytest.fixture
async def db_session():
    # 创建测试数据库会话
    async with AsyncSessionLocal() as session:
        yield session
        await session.rollback()

@pytest.mark.asyncio
async def test_user_crud(db_session):
    user_data = UserCreate(
        username="test",
        email="test@example.com",
        password="password"
    )
    user = await crud.create_user(db_session, user_data)
    assert user.username == "test"
```

## 性能优化

### 数据库连接池

```python
from sqlalchemy import create_engine
from sqlalchemy.pool import QueuePool

engine = create_engine(
    config.get_database_url(),
    poolclass=QueuePool,
    pool_size=20,
    max_overflow=0,
    pool_recycle=3600,
    pool_pre_ping=True
)
```

### 响应缓存

```python
from fastapi_cache import FastAPICache
from fastapi_cache.backends.redis import RedisBackend

@app.on_event("startup")
async def startup():
    redis = aioredis.from_url(config.get_redis_url())
    FastAPICache.init(RedisBackend(redis), prefix="fastapi-cache")

@app.get("/cached-data")
@cache(expire=600)
async def get_cached_data():
    return {"data": "expensive_computation_result"}
```

## 部署

### 使用 Uvicorn

```bash
# 生产环境部署
uvicorn app:app \
  --host 0.0.0.0 \
  --port 8000 \
  --workers 4 \
  --loop uvloop \
  --http httptools
```

### 使用 Gunicorn + Uvicorn

```bash
# gunicorn 配置
gunicorn app:app \
  -w 4 \
  -k uvicorn.workers.UvicornWorker \
  --bind 0.0.0.0:8000 \
  --max-requests 1000 \
  --max-requests-jitter 100
```

### Docker 部署

```dockerfile
FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

CMD ["uvicorn", "app:app", "--host", "0.0.0.0", "--port", "8000"]
```

## 监控

### 应用指标

```python
from prometheus_client import Counter, Histogram, generate_latest
from fastapi import Response

REQUEST_COUNT = Counter('requests_total', 'Total requests', ['method', 'endpoint'])
REQUEST_LATENCY = Histogram('request_duration_seconds', 'Request latency')

@app.middleware("http")
async def metrics_middleware(request: Request, call_next):
    start_time = time.time()
    response = await call_next(request)
    
    REQUEST_COUNT.labels(
        method=request.method,
        endpoint=request.url.path
    ).inc()
    
    REQUEST_LATENCY.observe(time.time() - start_time)
    
    return response

@app.get("/metrics")
async def metrics():
    return Response(generate_latest(), media_type="text/plain")
```

### 健康检查

```python
@app.get("/health/detailed")
async def detailed_health_check():
    checks = {
        "database": await check_database(),
        "redis": await check_redis(),
        "external_api": await check_external_api()
    }
    
    overall_status = "ok" if all(checks.values()) else "error"
    
    return {
        "status": overall_status,
        "checks": checks,
        "timestamp": datetime.utcnow().isoformat()
    }
```

## 安全

### HTTPS 重定向

```python
from fastapi.middleware.httpsredirect import HTTPSRedirectMiddleware

if config.ENV == "production":
    app.add_middleware(HTTPSRedirectMiddleware)
```

### 速率限制

```python
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded

limiter = Limiter(key_func=get_remote_address)
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

@app.post("/api/v1/auth/login")
@limiter.limit("5/minute")
async def login(request: Request, user_credentials: UserLogin):
    # 限制登录频率
    return await authenticate_user(user_credentials)
```

更多信息请参考 [主要手册](../../README.md)。