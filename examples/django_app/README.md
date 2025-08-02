# Django 应用示例

这是一个完整的 Django 应用示例，展示如何使用基于 `.env` 的多环境配置管理。

## 特性

- ✅ 基于环境变量的配置管理
- ✅ 多环境支持（开发/测试/生产）
- ✅ Django REST Framework API
- ✅ 数据库集成（PostgreSQL）
- ✅ Redis 缓存
- ✅ JWT 认证
- ✅ 权限管理
- ✅ 管理后台
- ✅ 国际化支持
- ✅ 静态文件处理
- ✅ 媒体文件上传
- ✅ Celery 异步任务
- ✅ Docker 部署

## 快速开始

### 1. 初始化项目

```bash
# 使用初始化脚本
./init_project.sh MyDjango django

# 或手动初始化
cp -r docs/init/examples/django_app/* .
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

### 4. 数据库设置

```bash
# 创建迁移文件
python manage.py makemigrations

# 应用迁移
python manage.py migrate

# 创建超级用户
python manage.py createsuperuser
```

### 5. 启动应用

```bash
# 开发环境
python manage.py runserver 0.0.0.0:8000

# 生产环境
gunicorn myproject.wsgi:application --bind 0.0.0.0:8000
```

## 项目结构

```
django_app/
├── manage.py               # Django 管理脚本
├── config.py              # 配置管理
├── requirements.txt       # 依赖包
├── myproject/             # 项目包
│   ├── __init__.py
│   ├── settings.py        # Django 设置
│   ├── urls.py           # URL 配置
│   ├── wsgi.py           # WSGI 配置
│   └── asgi.py           # ASGI 配置
├── apps/                  # 应用目录
│   ├── __init__.py
│   ├── users/            # 用户应用
│   ├── api/              # API 应用
│   └── core/             # 核心应用
├── static/               # 静态文件
├── media/                # 媒体文件
├── templates/            # 模板文件
├── locale/               # 国际化文件
├── tests/                # 测试文件
├── .env.example         # 配置模板
└── docker-compose.yml   # Docker 配置
```

## API 端点

### 认证
- `POST /api/auth/register/` - 用户注册
- `POST /api/auth/login/` - 用户登录
- `POST /api/auth/logout/` - 用户登出
- `POST /api/auth/refresh/` - 刷新令牌

### 用户管理
- `GET /api/users/` - 获取用户列表
- `GET /api/users/{id}/` - 获取用户详情
- `PUT /api/users/{id}/` - 更新用户信息
- `DELETE /api/users/{id}/` - 删除用户

### 管理后台
- `/admin/` - Django 管理后台

## 配置管理

### Django 设置集成

```python
# myproject/settings.py
from config import config
import os

# 基础配置
DEBUG = config.APP_DEBUG
SECRET_KEY = config.SECRET_KEY
ALLOWED_HOSTS = config.ALLOWED_HOSTS.split(',') if config.ALLOWED_HOSTS else []

# 数据库配置
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'HOST': config.DB_HOST,
        'PORT': config.DB_PORT,
        'NAME': config.DB_NAME,
        'USER': config.DB_USER,
        'PASSWORD': config.DB_PASSWORD,
        'OPTIONS': {
            'charset': 'utf8',
        },
    }
}

# 缓存配置
CACHES = {
    'default': {
        'BACKEND': 'django_redis.cache.RedisCache',
        'LOCATION': config.get_redis_url(),
        'OPTIONS': {
            'CLIENT_CLASS': 'django_redis.client.DefaultClient',
        }
    }
}

# 国际化
LANGUAGE_CODE = config.LANGUAGE_CODE
TIME_ZONE = config.TIME_ZONE
USE_I18N = True
USE_TZ = True

# 静态文件
STATIC_URL = '/static/'
STATIC_ROOT = os.path.join(BASE_DIR, 'staticfiles')
STATICFILES_DIRS = [
    os.path.join(BASE_DIR, 'static'),
]

# 媒体文件
MEDIA_URL = '/media/'
MEDIA_ROOT = os.path.join(BASE_DIR, 'media')
```

## 数据模型

### 用户模型扩展

```python
# apps/users/models.py
from django.contrib.auth.models import AbstractUser
from django.db import models

class User(AbstractUser):
    """扩展用户模型"""
    email = models.EmailField(unique=True)
    phone = models.CharField(max_length=20, blank=True)
    avatar = models.ImageField(upload_to='avatars/', blank=True)
    bio = models.TextField(max_length=500, blank=True)
    birth_date = models.DateField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['username']
    
    class Meta:
        db_table = 'auth_user'
        verbose_name = '用户'
        verbose_name_plural = '用户'
```

### 自定义模型

```python
# apps/core/models.py
from django.db import models
from django.contrib.auth import get_user_model

User = get_user_model()

class BaseModel(models.Model):
    """基础模型"""
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='更新时间')
    
    class Meta:
        abstract = True

class Post(BaseModel):
    """文章模型"""
    title = models.CharField(max_length=200, verbose_name='标题')
    content = models.TextField(verbose_name='内容')
    author = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name='作者')
    published = models.BooleanField(default=False, verbose_name='是否发布')
    
    class Meta:
        db_table = 'posts'
        verbose_name = '文章'
        verbose_name_plural = '文章'
        ordering = ['-created_at']
```

## REST API

### 序列化器

```python
# apps/api/serializers.py
from rest_framework import serializers
from django.contrib.auth import get_user_model
from apps.core.models import Post

User = get_user_model()

class UserSerializer(serializers.ModelSerializer):
    """用户序列化器"""
    
    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'first_name', 'last_name', 
                 'phone', 'bio', 'created_at']
        read_only_fields = ['id', 'created_at']

class UserCreateSerializer(serializers.ModelSerializer):
    """用户创建序列化器"""
    password = serializers.CharField(write_only=True, min_length=8)
    password_confirm = serializers.CharField(write_only=True)
    
    class Meta:
        model = User
        fields = ['username', 'email', 'password', 'password_confirm', 
                 'first_name', 'last_name']
    
    def validate(self, attrs):
        if attrs['password'] != attrs['password_confirm']:
            raise serializers.ValidationError("密码不匹配")
        return attrs
    
    def create(self, validated_data):
        validated_data.pop('password_confirm')
        user = User.objects.create_user(**validated_data)
        return user

class PostSerializer(serializers.ModelSerializer):
    """文章序列化器"""
    author = UserSerializer(read_only=True)
    
    class Meta:
        model = Post
        fields = ['id', 'title', 'content', 'author', 'published', 
                 'created_at', 'updated_at']
        read_only_fields = ['id', 'author', 'created_at', 'updated_at']
```

### API 视图

```python
# apps/api/views.py
from rest_framework import generics, status, permissions
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework_simplejwt.tokens import RefreshToken
from django.contrib.auth import authenticate
from django.contrib.auth import get_user_model
from .serializers import UserSerializer, UserCreateSerializer, PostSerializer
from apps.core.models import Post

User = get_user_model()

@api_view(['POST'])
@permission_classes([permissions.AllowAny])
def register(request):
    """用户注册"""
    serializer = UserCreateSerializer(data=request.data)
    if serializer.is_valid():
        user = serializer.save()
        refresh = RefreshToken.for_user(user)
        return Response({
            'message': '注册成功',
            'refresh': str(refresh),
            'access': str(refresh.access_token),
            'user': UserSerializer(user).data
        }, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

@api_view(['POST'])
@permission_classes([permissions.AllowAny])
def login(request):
    """用户登录"""
    username = request.data.get('username')
    password = request.data.get('password')
    
    if username and password:
        user = authenticate(username=username, password=password)
        if user:
            refresh = RefreshToken.for_user(user)
            return Response({
                'message': '登录成功',
                'refresh': str(refresh),
                'access': str(refresh.access_token),
                'user': UserSerializer(user).data
            })
    
    return Response({
        'error': '用户名或密码错误'
    }, status=status.HTTP_401_UNAUTHORIZED)

class UserListCreateView(generics.ListCreateAPIView):
    """用户列表和创建"""
    queryset = User.objects.all()
    serializer_class = UserSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        return User.objects.filter(is_active=True)

class UserDetailView(generics.RetrieveUpdateDestroyAPIView):
    """用户详情、更新和删除"""
    queryset = User.objects.all()
    serializer_class = UserSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_object(self):
        # 用户只能操作自己的信息
        return self.request.user

class PostListCreateView(generics.ListCreateAPIView):
    """文章列表和创建"""
    queryset = Post.objects.filter(published=True)
    serializer_class = PostSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]
    
    def perform_create(self, serializer):
        serializer.save(author=self.request.user)
```

## 中间件

### 自定义中间件

```python
# apps/core/middleware.py
import time
import logging
from django.utils.deprecation import MiddlewareMixin
from django.http import JsonResponse

logger = logging.getLogger(__name__)

class ProcessTimeMiddleware(MiddlewareMixin):
    """请求处理时间中间件"""
    
    def process_request(self, request):
        request._start_time = time.time()
    
    def process_response(self, request, response):
        if hasattr(request, '_start_time'):
            duration = time.time() - request._start_time
            response['X-Process-Time'] = str(duration)
        return response

class CorsMiddleware(MiddlewareMixin):
    """CORS 中间件"""
    
    def process_response(self, request, response):
        response['Access-Control-Allow-Origin'] = '*'
        response['Access-Control-Allow-Methods'] = 'GET, POST, PUT, DELETE, OPTIONS'
        response['Access-Control-Allow-Headers'] = 'Content-Type, Authorization'
        return response
```

## 缓存

### 视图缓存

```python
from django.views.decorators.cache import cache_page
from django.core.cache import cache

@cache_page(60 * 15)  # 缓存15分钟
def cached_view(request):
    """缓存视图"""
    return render(request, 'template.html')

# 手动缓存
def get_user_profile(user_id):
    """获取用户资料（带缓存）"""
    cache_key = f'user_profile_{user_id}'
    profile = cache.get(cache_key)
    
    if profile is None:
        try:
            profile = User.objects.get(id=user_id)
            cache.set(cache_key, profile, 300)  # 缓存5分钟
        except User.DoesNotExist:
            return None
    
    return profile
```

## 异步任务

### Celery 配置

```python
# myproject/celery.py
from celery import Celery
from config import config
import os

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'myproject.settings')

app = Celery('myproject')
app.config_from_object('django.conf:settings', namespace='CELERY')
app.conf.broker_url = config.get_redis_url()
app.conf.result_backend = config.get_redis_url()
app.autodiscover_tasks()

@app.task(bind=True)
def debug_task(self):
    print(f'Request: {self.request!r}')
```

### 异步任务示例

```python
# apps/core/tasks.py
from celery import shared_task
from django.core.mail import send_mail
from django.contrib.auth import get_user_model

User = get_user_model()

@shared_task
def send_welcome_email(user_id):
    """发送欢迎邮件"""
    try:
        user = User.objects.get(id=user_id)
        send_mail(
            '欢迎注册',
            f'欢迎 {user.username} 注册我们的平台！',
            'noreply@example.com',
            [user.email],
            fail_silently=False,
        )
        return f'邮件已发送给 {user.email}'
    except User.DoesNotExist:
        return '用户不存在'

@shared_task
def cleanup_old_data():
    """清理旧数据"""
    from datetime import datetime, timedelta
    from apps.core.models import Post
    
    # 删除30天前的未发布文章
    cutoff_date = datetime.now() - timedelta(days=30)
    deleted_count = Post.objects.filter(
        published=False,
        created_at__lt=cutoff_date
    ).delete()[0]
    
    return f'已清理 {deleted_count} 篇旧文章'
```

## 管理后台

### 自定义管理界面

```python
# apps/users/admin.py
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.contrib.auth import get_user_model

User = get_user_model()

@admin.register(User)
class UserAdmin(BaseUserAdmin):
    """用户管理"""
    list_display = ['username', 'email', 'first_name', 'last_name', 
                   'is_active', 'created_at']
    list_filter = ['is_active', 'is_staff', 'created_at']
    search_fields = ['username', 'email', 'first_name', 'last_name']
    ordering = ['-created_at']
    
    fieldsets = BaseUserAdmin.fieldsets + (
        ('额外信息', {
            'fields': ('phone', 'bio', 'birth_date', 'avatar')
        }),
        ('时间信息', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    readonly_fields = ['created_at', 'updated_at']

# apps/core/admin.py
from django.contrib import admin
from .models import Post

@admin.register(Post)
class PostAdmin(admin.ModelAdmin):
    """文章管理"""
    list_display = ['title', 'author', 'published', 'created_at']
    list_filter = ['published', 'created_at', 'author']
    search_fields = ['title', 'content']
    list_editable = ['published']
    readonly_fields = ['created_at', 'updated_at']
    
    def get_queryset(self, request):
        qs = super().get_queryset(request)
        if request.user.is_superuser:
            return qs
        return qs.filter(author=request.user)
```

## 国际化

### 设置翻译

```python
# myproject/settings.py
from django.utils.translation import gettext_lazy as _

LANGUAGES = [
    ('zh-hans', _('简体中文')),
    ('en', _('English')),
]

LOCALE_PATHS = [
    os.path.join(BASE_DIR, 'locale'),
]
```

### 在代码中使用翻译

```python
from django.utils.translation import gettext_lazy as _

class Post(models.Model):
    title = models.CharField(max_length=200, verbose_name=_('标题'))
    content = models.TextField(verbose_name=_('内容'))
    
    class Meta:
        verbose_name = _('文章')
        verbose_name_plural = _('文章')
```

### 生成翻译文件

```bash
# 生成翻译文件
python manage.py makemessages -l en

# 编译翻译文件
python manage.py compilemessages
```

## 测试

### 模型测试

```python
# tests/test_models.py
from django.test import TestCase
from django.contrib.auth import get_user_model
from apps.core.models import Post

User = get_user_model()

class PostModelTest(TestCase):
    """文章模型测试"""
    
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
    
    def test_create_post(self):
        """测试创建文章"""
        post = Post.objects.create(
            title='测试文章',
            content='这是测试内容',
            author=self.user
        )
        self.assertEqual(post.title, '测试文章')
        self.assertEqual(post.author, self.user)
        self.assertFalse(post.published)
```

### API 测试

```python
# tests/test_api.py
from rest_framework.test import APITestCase
from rest_framework import status
from django.contrib.auth import get_user_model
from django.urls import reverse

User = get_user_model()

class AuthAPITest(APITestCase):
    """认证 API 测试"""
    
    def test_user_registration(self):
        """测试用户注册"""
        url = reverse('api:register')
        data = {
            'username': 'testuser',
            'email': 'test@example.com',
            'password': 'testpass123',
            'password_confirm': 'testpass123'
        }
        response = self.client.post(url, data, format='json')
        
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertIn('access', response.data)
        self.assertTrue(User.objects.filter(username='testuser').exists())
    
    def test_user_login(self):
        """测试用户登录"""
        user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        
        url = reverse('api:login')
        data = {
            'username': 'testuser',
            'password': 'testpass123'
        }
        response = self.client.post(url, data, format='json')
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('access', response.data)
```

## 部署

### 生产环境设置

```python
# myproject/settings/production.py
from .base import *
from config import config

# 安全设置
DEBUG = False
ALLOWED_HOSTS = config.ALLOWED_HOSTS.split(',')

# 安全中间件
SECURE_SSL_REDIRECT = True
SECURE_HSTS_SECONDS = 31536000
SECURE_HSTS_INCLUDE_SUBDOMAINS = True
SECURE_HSTS_PRELOAD = True
SECURE_CONTENT_TYPE_NOSNIFF = True
SECURE_BROWSER_XSS_FILTER = True
X_FRAME_OPTIONS = 'DENY'

# 静态文件
STATICFILES_STORAGE = 'whitenoise.storage.CompressedManifestStaticFilesStorage'

# 日志配置
LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'handlers': {
        'file': {
            'level': 'INFO',
            'class': 'logging.FileHandler',
            'filename': config.LOG_DIR + '/django.log',
        },
    },
    'loggers': {
        'django': {
            'handlers': ['file'],
            'level': 'INFO',
            'propagate': True,
        },
    },
}
```

### Docker 部署

```dockerfile
FROM python:3.11-slim

ENV PYTHONUNBUFFERED=1

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

RUN python manage.py collectstatic --noinput

EXPOSE 8000

CMD ["gunicorn", "--bind", "0.0.0.0:8000", "myproject.wsgi:application"]
```

### 使用 nginx

```nginx
# nginx.conf
server {
    listen 80;
    server_name yourdomain.com;
    
    location /static/ {
        alias /app/staticfiles/;
    }
    
    location /media/ {
        alias /app/media/;
    }
    
    location / {
        proxy_pass http://web:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

## 常用命令

```bash
# 开发命令
python manage.py runserver              # 启动开发服务器
python manage.py shell                  # 进入 Django shell
python manage.py dbshell                # 进入数据库 shell

# 数据库命令
python manage.py makemigrations         # 创建迁移文件
python manage.py migrate                # 应用迁移
python manage.py showmigrations         # 显示迁移状态

# 静态文件命令
python manage.py collectstatic          # 收集静态文件
python manage.py findstatic             # 查找静态文件

# 缓存命令
python manage.py createcachetable       # 创建缓存表

# 国际化命令
python manage.py makemessages           # 生成翻译文件
python manage.py compilemessages        # 编译翻译文件

# 测试命令
python manage.py test                   # 运行测试
python manage.py test --coverage        # 运行测试并生成覆盖率

# Celery 命令
celery -A myproject worker -l info      # 启动 Celery worker
celery -A myproject beat -l info        # 启动 Celery beat
celery -A myproject flower              # 启动 Flower 监控
```

更多信息请参考 [主要手册](../../README.md)。