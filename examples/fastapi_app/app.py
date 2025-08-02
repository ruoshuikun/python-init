"""
FastAPI 应用示例
展示基于环境变量的配置管理、异步操作、自动文档生成等功能
"""

from fastapi import FastAPI, Depends, HTTPException, status, BackgroundTasks, Request
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy.orm import declarative_base, sessionmaker
from sqlalchemy import Column, Integer, String, Boolean, DateTime, select
from pydantic import BaseModel, EmailStr, validator
from datetime import datetime, timedelta
from typing import List, Optional, Dict, Any
import asyncio
import aioredis
import jwt
import bcrypt
import logging
import time
import json

# 导入配置
from config import config

# =================================
# FastAPI 应用配置
# =================================

app = FastAPI(
    title=config.APP_NAME,
    version=config.APP_VERSION,
    description="基于环境变量配置的 FastAPI 应用示例",
    debug=config.APP_DEBUG,
    docs_url="/docs" if config.APP_DEBUG else None,
    redoc_url="/redoc" if config.APP_DEBUG else None,
)

# =================================
# 中间件配置
# =================================

# CORS 中间件
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"] if config.is_development() else ["https://yourdomain.com"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 信任主机中间件
if config.is_production():
    app.add_middleware(
        TrustedHostMiddleware,
        allowed_hosts=["yourdomain.com", "*.yourdomain.com"]
    )

# 请求处理时间中间件
@app.middleware("http")
async def add_process_time_header(request: Request, call_next):
    start_time = time.time()
    response = await call_next(request)
    process_time = time.time() - start_time
    response.headers["X-Process-Time"] = str(process_time)
    return response

# =================================
# 数据库配置
# =================================

# 创建异步数据库引擎
async_engine = create_async_engine(
    config.get_database_url().replace("postgresql://", "postgresql+asyncpg://"),
    echo=config.APP_DEBUG,
    pool_size=20,
    max_overflow=0,
)

# 异步会话
AsyncSessionLocal = async_sessionmaker(
    async_engine, class_=AsyncSession, expire_on_commit=False
)

# 数据库基类
Base = declarative_base()

# =================================
# Redis 配置
# =================================

redis_client = None

async def get_redis():
    """获取 Redis 连接"""
    global redis_client
    if redis_client is None:
        try:
            redis_client = aioredis.from_url(
                config.get_redis_url(),
                encoding="utf-8",
                decode_responses=True
            )
            await redis_client.ping()
            app.logger.info("Redis 连接成功")
        except Exception as e:
            app.logger.warning(f"Redis 连接失败: {e}")
            redis_client = None
    return redis_client

# =================================
# 数据模型
# =================================

class User(Base):
    """用户数据模型"""
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(80), unique=True, index=True, nullable=False)
    email = Column(String(120), unique=True, index=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

# =================================
# Pydantic 模式
# =================================

class UserBase(BaseModel):
    """用户基础模式"""
    username: str
    email: EmailStr

class UserCreate(UserBase):
    """用户创建模式"""
    password: str
    
    @validator('password')
    def validate_password(cls, v):
        if len(v) < 8:
            raise ValueError('密码至少需要8个字符')
        return v

class UserUpdate(BaseModel):
    """用户更新模式"""
    email: Optional[EmailStr] = None

class UserResponse(UserBase):
    """用户响应模式"""
    id: int
    active: bool
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True

class UserLogin(BaseModel):
    """用户登录模式"""
    username: str
    password: str

class Token(BaseModel):
    """令牌模式"""
    access_token: str
    token_type: str = "bearer"
    expires_in: int

class HealthResponse(BaseModel):
    """健康检查响应模式"""
    status: str
    timestamp: str
    details: Optional[Dict[str, Any]] = None

# =================================
# 依赖注入
# =================================

async def get_db() -> AsyncSession:
    """获取数据库会话"""
    async with AsyncSessionLocal() as session:
        try:
            yield session
        finally:
            await session.close()

security = HTTPBearer()

async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: AsyncSession = Depends(get_db)
) -> User:
    """获取当前用户"""
    token = credentials.credentials
    
    try:
        payload = jwt.decode(
            token,
            config.JWT_SECRET_KEY,
            algorithms=["HS256"]
        )
        user_id = payload.get("sub")
        if user_id is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="无效的令牌"
            )
    except jwt.ExpiredSignatureError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="令牌已过期"
        )
    except jwt.JWTError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="无效的令牌"
        )
    
    # 从数据库获取用户
    result = await db.execute(select(User).where(User.id == int(user_id)))
    user = result.scalar_one_or_none()
    
    if user is None or not user.active:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="用户不存在或已被禁用"
        )
    
    return user

# =================================
# 工具函数
# =================================

def hash_password(password: str) -> str:
    """哈希密码"""
    return bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')

def verify_password(password: str, hashed: str) -> bool:
    """验证密码"""
    return bcrypt.checkpw(password.encode('utf-8'), hashed.encode('utf-8'))

def create_access_token(user_id: int) -> str:
    """创建访问令牌"""
    expire = datetime.utcnow() + timedelta(hours=24)
    payload = {
        "sub": str(user_id),
        "exp": expire,
        "iat": datetime.utcnow()
    }
    return jwt.encode(payload, config.JWT_SECRET_KEY, algorithm="HS256")

async def cache_get(key: str) -> Optional[str]:
    """从缓存获取数据"""
    redis = await get_redis()
    if redis:
        try:
            return await redis.get(key)
        except Exception as e:
            app.logger.warning(f"缓存读取失败: {e}")
    return None

async def cache_set(key: str, value: str, expire: int = 300) -> bool:
    """设置缓存数据"""
    redis = await get_redis()
    if redis:
        try:
            await redis.setex(key, expire, value)
            return True
        except Exception as e:
            app.logger.warning(f"缓存设置失败: {e}")
    return False

# =================================
# 认证路由
# =================================

@app.post("/api/v1/auth/register", response_model=Dict[str, Any], status_code=status.HTTP_201_CREATED)
async def register(user_data: UserCreate, db: AsyncSession = Depends(get_db)):
    """用户注册"""
    
    # 检查用户名是否存在
    result = await db.execute(select(User).where(User.username == user_data.username))
    if result.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="用户名已存在"
        )
    
    # 检查邮箱是否存在
    result = await db.execute(select(User).where(User.email == user_data.email))
    if result.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="邮箱已存在"
        )
    
    # 创建新用户
    user = User(
        username=user_data.username,
        email=user_data.email,
        password_hash=hash_password(user_data.password)
    )
    
    db.add(user)
    await db.commit()
    await db.refresh(user)
    
    # 生成访问令牌
    access_token = create_access_token(user.id)
    
    return {
        "message": "注册成功",
        "access_token": access_token,
        "token_type": "bearer",
        "expires_in": 86400,  # 24小时
        "user": UserResponse.from_orm(user)
    }

@app.post("/api/v1/auth/login", response_model=Dict[str, Any])
async def login(
    user_credentials: UserLogin,
    db: AsyncSession = Depends(get_db),
    background_tasks: BackgroundTasks = BackgroundTasks()
):
    """用户登录"""
    
    # 查找用户
    result = await db.execute(select(User).where(User.username == user_credentials.username))
    user = result.scalar_one_or_none()
    
    if not user or not verify_password(user_credentials.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="用户名或密码错误"
        )
    
    if not user.active:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="账户已被禁用"
        )
    
    # 生成访问令牌
    access_token = create_access_token(user.id)
    
    # 后台任务：缓存用户信息
    background_tasks.add_task(
        cache_user_info,
        user.id,
        user.username
    )
    
    return {
        "message": "登录成功",
        "access_token": access_token,
        "token_type": "bearer",
        "expires_in": 86400,
        "user": UserResponse.from_orm(user)
    }

async def cache_user_info(user_id: int, username: str):
    """缓存用户信息（后台任务）"""
    await cache_set(f"user:{user_id}", username, 3600)

# =================================
# 用户管理路由
# =================================

@app.get("/api/v1/users/", response_model=Dict[str, Any])
async def get_users(
    page: int = 1,
    per_page: int = 20,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """获取用户列表"""
    
    # 限制每页数量
    per_page = min(per_page, 100)
    offset = (page - 1) * per_page
    
    # 查询用户
    result = await db.execute(
        select(User)
        .where(User.active == True)
        .offset(offset)
        .limit(per_page)
    )
    users = result.scalars().all()
    
    # 查询总数
    count_result = await db.execute(
        select(User.id).where(User.active == True)
    )
    total = len(count_result.scalars().all())
    
    return {
        "users": [UserResponse.from_orm(user) for user in users],
        "pagination": {
            "page": page,
            "per_page": per_page,
            "total": total,
            "pages": (total + per_page - 1) // per_page
        }
    }

@app.get("/api/v1/users/{user_id}", response_model=UserResponse)
async def get_user(
    user_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """获取用户详情"""
    
    # 只允许用户查看自己的信息
    if current_user.id != user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="权限不足"
        )
    
    # 尝试从缓存获取
    cache_key = f"user_detail:{user_id}"
    cached_data = await cache_get(cache_key)
    if cached_data:
        return json.loads(cached_data)
    
    # 从数据库获取
    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="用户不存在"
        )
    
    user_data = UserResponse.from_orm(user)
    
    # 缓存结果
    await cache_set(cache_key, user_data.json(), 300)
    
    return user_data

@app.put("/api/v1/users/{user_id}", response_model=Dict[str, Any])
async def update_user(
    user_id: int,
    user_update: UserUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """更新用户信息"""
    
    # 只允许用户更新自己的信息
    if current_user.id != user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="权限不足"
        )
    
    # 检查邮箱唯一性
    if user_update.email:
        result = await db.execute(
            select(User).where(
                User.email == user_update.email,
                User.id != user_id
            )
        )
        if result.scalar_one_or_none():
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="邮箱已存在"
            )
        
        current_user.email = user_update.email
    
    current_user.updated_at = datetime.utcnow()
    await db.commit()
    await db.refresh(current_user)
    
    # 清除缓存
    redis = await get_redis()
    if redis:
        await redis.delete(f"user_detail:{user_id}")
    
    return {
        "message": "更新成功",
        "user": UserResponse.from_orm(current_user)
    }

# =================================
# 健康检查路由
# =================================

@app.get("/health", response_model=HealthResponse)
async def health_check():
    """应用健康检查"""
    return HealthResponse(
        status="ok",
        timestamp=datetime.utcnow().isoformat(),
        details={
            "app": config.APP_NAME,
            "version": config.APP_VERSION,
            "environment": config.ENV
        }
    )

@app.get("/health/db", response_model=HealthResponse)
async def health_check_db(db: AsyncSession = Depends(get_db)):
    """数据库健康检查"""
    try:
        await db.execute(select(1))
        return HealthResponse(
            status="ok",
            timestamp=datetime.utcnow().isoformat(),
            details={"database": "connected"}
        )
    except Exception as e:
        return HealthResponse(
            status="error",
            timestamp=datetime.utcnow().isoformat(),
            details={"database": "disconnected", "error": str(e)}
        )

@app.get("/health/redis", response_model=HealthResponse)
async def health_check_redis():
    """Redis 健康检查"""
    try:
        redis = await get_redis()
        if redis:
            await redis.ping()
            return HealthResponse(
                status="ok",
                timestamp=datetime.utcnow().isoformat(),
                details={"redis": "connected"}
            )
        else:
            return HealthResponse(
                status="warning",
                timestamp=datetime.utcnow().isoformat(),
                details={"redis": "not_configured"}
            )
    except Exception as e:
        return HealthResponse(
            status="error",
            timestamp=datetime.utcnow().isoformat(),
            details={"redis": "disconnected", "error": str(e)}
        )

# =================================
# 根路由
# =================================

@app.get("/", response_model=Dict[str, Any])
async def root():
    """根路由"""
    return {
        "message": f"欢迎使用 {config.APP_NAME}!",
        "version": config.APP_VERSION,
        "environment": config.ENV,
        "debug": config.APP_DEBUG,
        "docs_url": "/docs" if config.APP_DEBUG else None,
        "redoc_url": "/redoc" if config.APP_DEBUG else None,
        "endpoints": {
            "auth": {
                "register": "/api/v1/auth/register",
                "login": "/api/v1/auth/login"
            },
            "users": {
                "list": "/api/v1/users/",
                "detail": "/api/v1/users/{user_id}",
                "update": "/api/v1/users/{user_id}"
            },
            "health": {
                "app": "/health",
                "database": "/health/db",
                "redis": "/health/redis"
            }
        }
    }

# =================================
# 错误处理
# =================================

@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    """HTTP 异常处理"""
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "error": exc.detail,
            "status_code": exc.status_code,
            "timestamp": datetime.utcnow().isoformat()
        }
    )

@app.exception_handler(Exception)
async def general_exception_handler(request: Request, exc: Exception):
    """通用异常处理"""
    app.logger.error(f"未处理的异常: {exc}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={
            "error": "内部服务器错误",
            "status_code": 500,
            "timestamp": datetime.utcnow().isoformat()
        }
    )

# =================================
# 应用事件
# =================================

@app.on_event("startup")
async def startup_event():
    """应用启动事件"""
    
    # 验证配置
    try:
        config.validate_and_raise()
        app.logger.info("配置验证通过")
    except Exception as e:
        app.logger.error(f"配置错误: {e}")
        raise
    
    # 创建数据库表
    async with async_engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    
    app.logger.info(f"启动 {config.APP_NAME} - 环境: {config.ENV}")

@app.on_event("shutdown")
async def shutdown_event():
    """应用关闭事件"""
    
    # 关闭 Redis 连接
    if redis_client:
        await redis_client.close()
    
    # 关闭数据库连接
    await async_engine.dispose()
    
    app.logger.info(f"{config.APP_NAME} 已关闭")

# =================================
# 主函数
# =================================

if __name__ == "__main__":
    import uvicorn
    
    # 配置日志
    logging.basicConfig(
        level=getattr(logging, config.LOG_LEVEL),
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    # 启动应用
    uvicorn.run(
        "app:app",
        host=config.APP_HOST,
        port=config.APP_PORT,
        reload=config.APP_DEBUG,
        log_level=config.LOG_LEVEL.lower()
    )