# 项目配置管理初始化手册

本手册提供基于 `.env` 文件的多环境配置管理方案，可作为所有后续项目的标准初始化模板。

## 📋 目录结构

```
docs/init/
├── README.md                 # 本手册
├── SETUP_GUIDE.md           # 详细设置指南
├── templates/               # 配置模板文件
│   ├── env.template         # .env 文件模板
│   ├── config.py.template   # 配置管理模块模板
│   ├── docker-compose.yml.template
│   └── Dockerfile.template
├── scripts/                 # 自动化脚本
│   ├── init_project.sh      # 项目初始化脚本
│   ├── switch_env.sh        # 环境切换脚本
│   └── validate_config.py   # 配置验证脚本
└── examples/                # 使用示例
    ├── flask_app/           # Flask 应用示例
    ├── fastapi_app/         # FastAPI 应用示例
    └── django_app/          # Django 应用示例
```

## 🚀 快速开始

### 1. 使用自动化脚本初始化新项目

```bash
# 复制初始化脚本到新项目目录
cp docs/init/scripts/init_project.sh /path/to/new-project/
cd /path/to/new-project/

# 运行初始化脚本
./init_project.sh
```

### 2. 手动初始化步骤

```bash
# 1. 复制配置模板
cp docs/init/templates/env.template .env.example
cp docs/init/templates/config.py.template config.py
cp docs/init/templates/switch_env.sh.template switch_env.sh

# 2. 创建环境配置文件
cp .env.example .env
cp .env.example .env.development
cp .env.example .env.production

# 3. 设置脚本权限
chmod +x switch_env.sh

# 4. 编辑配置文件
vim .env
```

## 🔧 核心功能

### 1. 统一配置管理
- 所有配置集中在 `.env` 文件中
- 支持不同环境的配置文件
- 配置验证和类型转换

### 2. 环境切换
- 一键切换开发/测试/生产环境
- 环境配置隔离
- 配置变更自动生效

### 3. Docker 支持
- 容器化部署配置
- 多环境 Docker Compose
- 构建时参数传递

### 4. 配置验证
- 自动验证配置格式
- 类型检查和范围验证
- 错误提示和修复建议

## 📝 配置项规范

### 通用配置项
```bash
# 应用基础配置
APP_NAME=项目名称
APP_VERSION=1.0.0
APP_PORT=8000
APP_HOST=0.0.0.0
APP_DEBUG=true

# 环境配置
ENV=development
ENVIRONMENT=local

# 数据库配置
DB_HOST=localhost
DB_PORT=5432
DB_NAME=database_name
DB_USER=username
DB_PASSWORD=password

# Redis配置
REDIS_HOST=localhost
REDIS_PORT=6379
REDIS_DB=0

# 文件存储配置
UPLOAD_DIR=uploads
STATIC_DIR=static
LOG_DIR=logs

# 第三方服务配置
API_KEY=your_api_key
SECRET_KEY=your_secret_key
```

### Web 框架特定配置

#### Flask
```bash
FLASK_APP=app.py
FLASK_ENV=development
FLASK_DEBUG=true
SECRET_KEY=your-secret-key
```

#### FastAPI
```bash
FASTAPI_TITLE=API Title
FASTAPI_VERSION=1.0.0
FASTAPI_DEBUG=true
```

#### Django
```bash
DJANGO_SECRET_KEY=your-django-secret-key
DJANGO_DEBUG=true
DJANGO_ALLOWED_HOSTS=localhost,127.0.0.1
```

## 🏗️ 集成指南

### Flask 应用集成
```python
from config import config

app = Flask(__name__)
app.config['SECRET_KEY'] = config.SECRET_KEY

if __name__ == '__main__':
    app.run(
        host=config.APP_HOST,
        port=config.APP_PORT,
        debug=config.APP_DEBUG
    )
```

### FastAPI 应用集成
```python
from config import config
import uvicorn

app = FastAPI(
    title=config.APP_NAME,
    version=config.APP_VERSION,
    debug=config.APP_DEBUG
)

if __name__ == "__main__":
    uvicorn.run(
        app,
        host=config.APP_HOST,
        port=config.APP_PORT,
        debug=config.APP_DEBUG
    )
```

### Docker 集成
```dockerfile
# 使用环境变量
ARG APP_PORT=8000
EXPOSE ${APP_PORT}

# 复制配置文件
COPY .env .
COPY config.py .
```

```yaml
# docker-compose.yml
services:
  app:
    build:
      context: .
      args:
        - APP_PORT=${APP_PORT:-8000}
    ports:
      - "${APP_PORT:-8000}:8000"
    env_file:
      - .env
```

## 🔒 安全最佳实践

### 1. 环境变量安全
- 将 `.env` 添加到 `.gitignore`
- 使用 `.env.example` 作为模板
- 生产环境使用密钥管理服务

### 2. 配置验证
- 验证必需的配置项
- 检查配置值的格式和范围
- 提供默认值和错误处理

### 3. 敏感信息处理
```bash
# 使用强密码
DB_PASSWORD=$(openssl rand -base64 32)

# 生成密钥
SECRET_KEY=$(python -c 'import secrets; print(secrets.token_hex(32))')
```

## 📚 进阶使用

### 1. 自定义配置类
```python
class ProductionConfig(Config):
    """生产环境配置"""
    DEBUG = False
    TESTING = False
    
class DevelopmentConfig(Config):
    """开发环境配置"""
    DEBUG = True
    TESTING = True
```

### 2. 配置缓存和热重载
```python
class Config:
    _instance = None
    _config_cache = {}
    
    @classmethod
    def reload(cls):
        """重新加载配置"""
        load_dotenv(override=True)
        cls._config_cache.clear()
```

### 3. 配置监控和日志
```python
import logging

logger = logging.getLogger(__name__)

class Config:
    @classmethod
    def validate(cls):
        """配置验证"""
        errors = []
        
        # 验证逻辑...
        
        if errors:
            logger.error(f"配置验证失败: {errors}")
            raise ValueError("配置验证失败")
        
        logger.info("配置验证通过")
```

## 🐛 故障排查

### 常见问题

1. **配置文件不存在**
   ```bash
   # 解决方案
   cp .env.example .env
   ```

2. **环境变量未生效**
   ```bash
   # 检查文件格式
   cat .env | grep -v '^#' | grep -v '^$'
   
   # 重新加载
   source .env
   ```

3. **端口冲突**
   ```bash
   # 检查端口占用
   netstat -tlnp | grep :8000
   
   # 修改端口配置
   vim .env
   ```

4. **Docker 构建失败**
   ```bash
   # 检查 Dockerfile 中的环境变量
   docker build --build-arg APP_PORT=8000 .
   ```

### 调试工具

```bash
# 验证配置
python scripts/validate_config.py

# 查看当前配置
python -c "from config import config; config.debug_info()"

# 测试环境切换
./switch_env.sh development
./switch_env.sh production
```

## 📞 支持和贡献

如需帮助或想要贡献，请参考：
- [设置指南](SETUP_GUIDE.md)
- [示例项目](examples/)
- [脚本文档](scripts/)

---

**版本**: 1.0.0  
**最后更新**: 2025-01-02  
**维护者**: 开发团队