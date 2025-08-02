# 详细设置指南

本指南详细说明如何在新项目中实施基于 `.env` 的多环境配置管理方案。

## 🎯 设置目标

- ✅ 统一配置管理
- ✅ 多环境支持
- ✅ 配置验证
- ✅ Docker 集成
- ✅ 安全最佳实践

## 📋 前置要求

### 系统要求
- Python 3.8+
- Docker & Docker Compose (可选)
- Git

### 依赖包
```bash
pip install python-dotenv
```

## 🔧 详细安装步骤

### 步骤 1: 项目结构设置

```bash
# 1. 创建新项目目录
mkdir my-new-project
cd my-new-project

# 2. 初始化 Git 仓库
git init

# 3. 创建基础目录结构
mkdir -p {config,scripts,docs,tests}
```

### 步骤 2: 复制配置模板

```bash
# 从现有项目复制模板文件
cp /path/to/python-api/docs/init/templates/* .
cp /path/to/python-api/docs/init/scripts/* scripts/

# 或者使用初始化脚本
./scripts/init_project.sh
```

### 步骤 3: 配置环境文件

#### 3.1 创建 .env.example (模板文件)
```bash
cat > .env.example << 'EOF'
# =================================
# 项目基础配置
# =================================
APP_NAME=MyProject
APP_VERSION=1.0.0
APP_PORT=8000
APP_HOST=0.0.0.0
APP_DEBUG=true

# =================================
# 环境配置
# =================================
ENV=development
ENVIRONMENT=local

# =================================
# 数据库配置
# =================================
DB_HOST=localhost
DB_PORT=5432
DB_NAME=myproject_db
DB_USER=myproject_user
DB_PASSWORD=your_password_here

# =================================
# Redis 配置
# =================================
REDIS_HOST=localhost
REDIS_PORT=6379
REDIS_DB=0
REDIS_PASSWORD=

# =================================
# 文件存储配置
# =================================
UPLOAD_DIR=uploads
STATIC_DIR=static
LOG_DIR=logs
MAX_FILE_SIZE=10485760

# =================================
# 安全配置
# =================================
SECRET_KEY=your-secret-key-here
JWT_SECRET_KEY=your-jwt-secret-here
ENCRYPTION_KEY=your-encryption-key-here

# =================================
# 第三方服务配置
# =================================
EMAIL_HOST=smtp.gmail.com
EMAIL_PORT=587
EMAIL_USER=your-email@gmail.com
EMAIL_PASSWORD=your-email-password

# 云存储配置
AWS_ACCESS_KEY_ID=your-aws-access-key
AWS_SECRET_ACCESS_KEY=your-aws-secret-key
AWS_BUCKET_NAME=your-bucket-name
AWS_REGION=us-east-1

# =================================
# 监控和日志配置
# =================================
LOG_LEVEL=INFO
SENTRY_DSN=your-sentry-dsn
METRICS_ENABLED=true

# =================================
# 性能配置
# =================================
WORKER_PROCESSES=4
WORKER_CLASS=sync
TIMEOUT=300
KEEPALIVE=5
MAX_REQUESTS=1000
MAX_REQUESTS_JITTER=50

# =================================
# 功能开关
# =================================
FEATURE_EMAIL_VERIFICATION=true
FEATURE_RATE_LIMITING=true
FEATURE_CACHING=true
FEATURE_ANALYTICS=false
EOF
```

#### 3.2 创建环境特定配置

**开发环境 (.env.development)**
```bash
cat > .env.development << 'EOF'
# 开发环境配置
APP_NAME=MyProject-Dev
APP_PORT=8000
APP_DEBUG=true
ENV=development

# 开发数据库
DB_HOST=localhost
DB_NAME=myproject_dev
DB_USER=dev_user
DB_PASSWORD=dev_password

# 开发Redis
REDIS_HOST=localhost
REDIS_DB=0

# 开发日志
LOG_LEVEL=DEBUG
METRICS_ENABLED=false

# 开发功能开关
FEATURE_EMAIL_VERIFICATION=false
FEATURE_RATE_LIMITING=false
FEATURE_ANALYTICS=true
EOF
```

**生产环境 (.env.production)**
```bash
cat > .env.production << 'EOF'
# 生产环境配置
APP_NAME=MyProject
APP_PORT=80
APP_DEBUG=false
ENV=production

# 生产数据库
DB_HOST=prod-db-server
DB_NAME=myproject_prod
DB_USER=prod_user
DB_PASSWORD=strong_production_password

# 生产Redis
REDIS_HOST=prod-redis-server
REDIS_DB=0

# 生产日志
LOG_LEVEL=INFO
METRICS_ENABLED=true

# 生产功能开关
FEATURE_EMAIL_VERIFICATION=true
FEATURE_RATE_LIMITING=true
FEATURE_ANALYTICS=true
EOF
```

### 步骤 4: 创建配置管理模块

```python
# config.py
import os
import logging
from typing import Optional, List, Dict, Any
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

logger = logging.getLogger(__name__)

class ConfigError(Exception):
    """配置错误异常"""
    pass

class Config:
    """应用配置管理类"""
    
    # 基础配置
    APP_NAME: str = os.getenv('APP_NAME', 'MyProject')
    APP_VERSION: str = os.getenv('APP_VERSION', '1.0.0')
    APP_PORT: int = int(os.getenv('APP_PORT', 8000))
    APP_HOST: str = os.getenv('APP_HOST', '0.0.0.0')
    APP_DEBUG: bool = os.getenv('APP_DEBUG', 'false').lower() == 'true'
    
    # 环境配置
    ENV: str = os.getenv('ENV', 'development')
    ENVIRONMENT: str = os.getenv('ENVIRONMENT', 'local')
    
    # 数据库配置
    DB_HOST: str = os.getenv('DB_HOST', 'localhost')
    DB_PORT: int = int(os.getenv('DB_PORT', 5432))
    DB_NAME: str = os.getenv('DB_NAME', 'myproject')
    DB_USER: str = os.getenv('DB_USER', 'user')
    DB_PASSWORD: str = os.getenv('DB_PASSWORD', 'password')
    
    # Redis配置
    REDIS_HOST: str = os.getenv('REDIS_HOST', 'localhost')
    REDIS_PORT: int = int(os.getenv('REDIS_PORT', 6379))
    REDIS_DB: int = int(os.getenv('REDIS_DB', 0))
    REDIS_PASSWORD: Optional[str] = os.getenv('REDIS_PASSWORD') or None
    
    # 文件存储配置
    UPLOAD_DIR: str = os.getenv('UPLOAD_DIR', 'uploads')
    STATIC_DIR: str = os.getenv('STATIC_DIR', 'static')
    LOG_DIR: str = os.getenv('LOG_DIR', 'logs')
    MAX_FILE_SIZE: int = int(os.getenv('MAX_FILE_SIZE', 10485760))  # 10MB
    
    # 安全配置
    SECRET_KEY: str = os.getenv('SECRET_KEY', 'dev-secret-key')
    JWT_SECRET_KEY: str = os.getenv('JWT_SECRET_KEY', 'dev-jwt-secret')
    ENCRYPTION_KEY: str = os.getenv('ENCRYPTION_KEY', 'dev-encryption-key')
    
    # 第三方服务配置
    EMAIL_HOST: str = os.getenv('EMAIL_HOST', 'localhost')
    EMAIL_PORT: int = int(os.getenv('EMAIL_PORT', 587))
    EMAIL_USER: str = os.getenv('EMAIL_USER', '')
    EMAIL_PASSWORD: str = os.getenv('EMAIL_PASSWORD', '')
    
    # 云存储配置
    AWS_ACCESS_KEY_ID: str = os.getenv('AWS_ACCESS_KEY_ID', '')
    AWS_SECRET_ACCESS_KEY: str = os.getenv('AWS_SECRET_ACCESS_KEY', '')
    AWS_BUCKET_NAME: str = os.getenv('AWS_BUCKET_NAME', '')
    AWS_REGION: str = os.getenv('AWS_REGION', 'us-east-1')
    
    # 监控和日志配置
    LOG_LEVEL: str = os.getenv('LOG_LEVEL', 'INFO')
    SENTRY_DSN: str = os.getenv('SENTRY_DSN', '')
    METRICS_ENABLED: bool = os.getenv('METRICS_ENABLED', 'false').lower() == 'true'
    
    # 性能配置
    WORKER_PROCESSES: int = int(os.getenv('WORKER_PROCESSES', 4))
    WORKER_CLASS: str = os.getenv('WORKER_CLASS', 'sync')
    TIMEOUT: int = int(os.getenv('TIMEOUT', 300))
    KEEPALIVE: int = int(os.getenv('KEEPALIVE', 5))
    MAX_REQUESTS: int = int(os.getenv('MAX_REQUESTS', 1000))
    MAX_REQUESTS_JITTER: int = int(os.getenv('MAX_REQUESTS_JITTER', 50))
    
    # 功能开关
    FEATURE_EMAIL_VERIFICATION: bool = os.getenv('FEATURE_EMAIL_VERIFICATION', 'true').lower() == 'true'
    FEATURE_RATE_LIMITING: bool = os.getenv('FEATURE_RATE_LIMITING', 'true').lower() == 'true'
    FEATURE_CACHING: bool = os.getenv('FEATURE_CACHING', 'true').lower() == 'true'
    FEATURE_ANALYTICS: bool = os.getenv('FEATURE_ANALYTICS', 'false').lower() == 'true'
    
    @classmethod
    def get_database_url(cls) -> str:
        """获取数据库连接URL"""
        return f"postgresql://{cls.DB_USER}:{cls.DB_PASSWORD}@{cls.DB_HOST}:{cls.DB_PORT}/{cls.DB_NAME}"
    
    @classmethod
    def get_redis_url(cls) -> str:
        """获取Redis连接URL"""
        auth = f":{cls.REDIS_PASSWORD}@" if cls.REDIS_PASSWORD else ""
        return f"redis://{auth}{cls.REDIS_HOST}:{cls.REDIS_PORT}/{cls.REDIS_DB}"
    
    @classmethod
    def is_development(cls) -> bool:
        """判断是否为开发环境"""
        return cls.ENV in ['development', 'dev', 'local']
    
    @classmethod
    def is_production(cls) -> bool:
        """判断是否为生产环境"""
        return cls.ENV in ['production', 'prod']
    
    @classmethod
    def is_testing(cls) -> bool:
        """判断是否为测试环境"""
        return cls.ENV in ['testing', 'test']
    
    @classmethod
    def validate(cls) -> List[str]:
        """验证配置并返回错误列表"""
        errors = []
        
        # 验证必需的配置项
        required_configs = [
            ('APP_NAME', cls.APP_NAME),
            ('SECRET_KEY', cls.SECRET_KEY),
            ('DB_NAME', cls.DB_NAME),
            ('DB_USER', cls.DB_USER),
        ]
        
        for config_name, config_value in required_configs:
            if not config_value or config_value.startswith('your-') or config_value.startswith('dev-'):
                errors.append(f"{config_name} 未正确设置")
        
        # 验证端口范围
        if not (1 <= cls.APP_PORT <= 65535):
            errors.append(f"APP_PORT 必须在 1-65535 范围内，当前值: {cls.APP_PORT}")
        
        if not (1 <= cls.DB_PORT <= 65535):
            errors.append(f"DB_PORT 必须在 1-65535 范围内，当前值: {cls.DB_PORT}")
        
        if not (1 <= cls.REDIS_PORT <= 65535):
            errors.append(f"REDIS_PORT 必须在 1-65535 范围内，当前值: {cls.REDIS_PORT}")
        
        # 验证环境值
        valid_envs = ['development', 'dev', 'testing', 'test', 'production', 'prod', 'local']
        if cls.ENV not in valid_envs:
            errors.append(f"ENV 必须是 {valid_envs} 中的一个，当前值: {cls.ENV}")
        
        # 验证日志级别
        valid_log_levels = ['DEBUG', 'INFO', 'WARNING', 'ERROR', 'CRITICAL']
        if cls.LOG_LEVEL not in valid_log_levels:
            errors.append(f"LOG_LEVEL 必须是 {valid_log_levels} 中的一个，当前值: {cls.LOG_LEVEL}")
        
        # 生产环境特殊验证
        if cls.is_production():
            if cls.SECRET_KEY.startswith('dev-'):
                errors.append("生产环境不能使用开发环境的 SECRET_KEY")
            
            if cls.APP_DEBUG:
                errors.append("生产环境不能开启 DEBUG 模式")
        
        return errors
    
    @classmethod
    def validate_and_raise(cls) -> None:
        """验证配置，如果有错误则抛出异常"""
        errors = cls.validate()
        if errors:
            error_msg = "配置验证失败:\n" + "\n".join(f"- {error}" for error in errors)
            logger.error(error_msg)
            raise ConfigError(error_msg)
        
        logger.info(f"配置验证通过 - 环境: {cls.ENV}")
    
    @classmethod
    def debug_info(cls) -> Dict[str, Any]:
        """获取调试信息（隐藏敏感信息）"""
        sensitive_keys = ['PASSWORD', 'SECRET', 'KEY', 'TOKEN']
        
        debug_info = {}
        for attr_name in dir(cls):
            if not attr_name.startswith('_') and attr_name.isupper():
                value = getattr(cls, attr_name)
                
                # 隐藏敏感信息
                if any(sensitive_key in attr_name for sensitive_key in sensitive_keys):
                    value = "***HIDDEN***" if value else ""
                
                debug_info[attr_name] = value
        
        return debug_info
    
    @classmethod
    def print_debug_info(cls) -> None:
        """打印调试信息"""
        info = cls.debug_info()
        print(f"\n{'='*50}")
        print(f"配置信息 - 环境: {cls.ENV}")
        print(f"{'='*50}")
        
        categories = {
            '应用配置': ['APP_NAME', 'APP_VERSION', 'APP_PORT', 'APP_HOST', 'APP_DEBUG'],
            '环境配置': ['ENV', 'ENVIRONMENT'],
            '数据库配置': ['DB_HOST', 'DB_PORT', 'DB_NAME', 'DB_USER', 'DB_PASSWORD'],
            'Redis配置': ['REDIS_HOST', 'REDIS_PORT', 'REDIS_DB', 'REDIS_PASSWORD'],
            '性能配置': ['WORKER_PROCESSES', 'WORKER_CLASS', 'TIMEOUT'],
            '功能开关': ['FEATURE_EMAIL_VERIFICATION', 'FEATURE_RATE_LIMITING', 'FEATURE_CACHING'],
        }
        
        for category, keys in categories.items():
            print(f"\n{category}:")
            for key in keys:
                if key in info:
                    print(f"  {key}: {info[key]}")
        
        print(f"\n{'='*50}")

# 创建全局配置实例
config = Config()

# 如果是主模块运行，进行配置验证
if __name__ == "__main__":
    try:
        config.validate_and_raise()
        config.print_debug_info()
    except ConfigError as e:
        print(f"配置错误: {e}")
        exit(1)
```

### 步骤 5: 创建环境切换脚本

```bash
cat > switch_env.sh << 'EOF'
#!/bin/bash

# 环境切换脚本
# 用法: ./switch_env.sh [development|production|testing|local]

set -e

ENV=${1:-local}
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# 日志函数
log_info() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

log_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

log_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

log_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# 验证环境参数
validate_env() {
    case $ENV in
        "development"|"dev")
            ENV_FILE=".env.development"
            ENV_NAME="开发环境"
            ;;
        "production"|"prod")
            ENV_FILE=".env.production"
            ENV_NAME="生产环境"
            ;;
        "testing"|"test")
            ENV_FILE=".env.testing"
            ENV_NAME="测试环境"
            ;;
        "local")
            ENV_FILE=".env.example"
            ENV_NAME="本地环境"
            ;;
        *)
            log_error "未知环境 '$ENV'"
            echo "用法: $0 [development|production|testing|local]"
            echo ""
            echo "可用环境:"
            echo "  development, dev  - 开发环境"
            echo "  production, prod  - 生产环境"
            echo "  testing, test     - 测试环境"
            echo "  local             - 本地环境"
            exit 1
            ;;
    esac
}

# 备份当前配置
backup_current_env() {
    if [ -f ".env" ]; then
        BACKUP_FILE=".env.backup.$(date +%Y%m%d_%H%M%S)"
        log_info "备份当前配置到 $BACKUP_FILE"
        cp .env "$BACKUP_FILE"
    fi
}

# 切换环境
switch_environment() {
    if [ ! -f "$ENV_FILE" ]; then
        log_error "环境配置文件 '$ENV_FILE' 不存在"
        
        if [ "$ENV_FILE" = ".env.example" ]; then
            log_info "创建默认配置文件..."
            create_default_env
        else
            log_info "您可以从模板创建配置文件:"
            echo "  cp .env.example $ENV_FILE"
            echo "  vim $ENV_FILE"
            exit 1
        fi
    fi
    
    log_info "切换到 $ENV_NAME..."
    cp "$ENV_FILE" .env
    log_success "已切换到 $ENV_NAME 配置"
}

# 创建默认配置文件
create_default_env() {
    cat > .env.example << 'EOL'
# 项目基础配置
APP_NAME=MyProject
APP_VERSION=1.0.0
APP_PORT=8000
APP_HOST=0.0.0.0
APP_DEBUG=true

# 环境配置
ENV=local
ENVIRONMENT=local

# 数据库配置
DB_HOST=localhost
DB_PORT=5432
DB_NAME=myproject
DB_USER=user
DB_PASSWORD=password

# Redis配置
REDIS_HOST=localhost
REDIS_PORT=6379
REDIS_DB=0

# 安全配置
SECRET_KEY=dev-secret-key
JWT_SECRET_KEY=dev-jwt-secret

# 日志配置
LOG_LEVEL=INFO
EOL
    log_success "已创建默认配置文件 .env.example"
}

# 显示当前配置
show_current_config() {
    echo ""
    log_info "当前配置摘要:"
    echo "=============================="
    
    if [ -f ".env" ]; then
        # 显示主要配置项
        grep -E "^(APP_NAME|APP_PORT|ENV|APP_DEBUG|DB_HOST|REDIS_HOST)=" .env 2>/dev/null || log_warning "配置文件格式可能有问题"
    else
        log_warning ".env 文件不存在"
    fi
    
    echo "=============================="
}

# 验证配置
validate_config() {
    log_info "验证配置..."
    
    # 检查是否有 Python 和配置模块
    if command -v python3 &> /dev/null && [ -f "config.py" ]; then
        if python3 -c "from config import config; config.validate_and_raise()" 2>/dev/null; then
            log_success "配置验证通过"
        else
            log_warning "配置验证失败，请检查 .env 文件"
            python3 -c "from config import config; config.validate_and_raise()" 2>&1 || true
        fi
    else
        log_info "跳过配置验证（缺少 Python 或 config.py）"
    fi
}

# 显示使用提示
show_usage_tips() {
    echo ""
    log_info "使用提示:"
    echo "• 启动应用: python app.py"
    echo "• Docker: docker-compose up --build"
    echo "• 查看配置: python -c 'from config import config; config.print_debug_info()'"
    echo "• 验证配置: python config.py"
}

# 主函数
main() {
    log_info "项目环境切换工具"
    
    validate_env
    backup_current_env
    switch_environment
    show_current_config
    validate_config
    show_usage_tips
    
    echo ""
    log_success "环境切换完成！"
}

# 如果是直接运行此脚本
if [[ "${BASH_SOURCE[0]}" == "${0}" ]]; then
    main "$@"
fi
EOF

chmod +x switch_env.sh
```

### 步骤 6: 更新 .gitignore

```bash
cat >> .gitignore << 'EOF'

# 环境配置文件
.env
.env.local
.env.*.local
.env.backup.*

# 但保留模板和环境特定文件
!.env.example
!.env.development
!.env.production
!.env.testing

# 日志文件
logs/
*.log

# 上传文件
uploads/
temp/

# 缓存文件
.cache/
__pycache__/
*.pyc
*.pyo

# IDE 文件
.vscode/
.idea/
*.swp
*.swo

# 系统文件
.DS_Store
Thumbs.db
EOF
```

### 步骤 7: 创建验证脚本

```python
# scripts/validate_config.py
#!/usr/bin/env python3
"""
配置验证脚本
用法: python scripts/validate_config.py [environment]
"""

import sys
import os
from pathlib import Path

# 添加项目根目录到 Python 路径
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

try:
    from config import config, ConfigError
except ImportError:
    print("错误: 无法导入配置模块，请确保 config.py 文件存在")
    sys.exit(1)

def main():
    """主函数"""
    env = sys.argv[1] if len(sys.argv) > 1 else None
    
    if env:
        # 切换到指定环境
        env_file = f".env.{env}" if env != "local" else ".env.example"
        if os.path.exists(env_file):
            # 临时切换环境变量
            os.system(f"cp {env_file} .env.temp")
            os.environ.clear()
            
            # 重新加载环境变量
            with open(".env.temp", "r") as f:
                for line in f:
                    line = line.strip()
                    if line and not line.startswith("#") and "=" in line:
                        key, value = line.split("=", 1)
                        os.environ[key.strip()] = value.strip()
            
            # 清理临时文件
            os.remove(".env.temp")
            print(f"验证环境: {env}")
        else:
            print(f"错误: 环境配置文件 {env_file} 不存在")
            sys.exit(1)
    
    try:
        # 验证配置
        config.validate_and_raise()
        
        # 显示配置信息
        config.print_debug_info()
        
        print(f"\n✅ 配置验证通过！")
        
    except ConfigError as e:
        print(f"\n❌ 配置验证失败:")
        print(str(e))
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ 验证过程中发生错误: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
```

### 步骤 8: 创建 Docker 配置

#### Dockerfile
```dockerfile
# Dockerfile
FROM python:3.11-slim

# 设置工作目录
WORKDIR /app

# 安装系统依赖
RUN apt-get update && apt-get install -y \
    curl \
    && rm -rf /var/lib/apt/lists/*

# 复制依赖文件
COPY requirements.txt .

# 安装 Python 依赖
RUN pip install --no-cache-dir -r requirements.txt

# 复制应用代码
COPY . .

# 创建必要的目录
RUN mkdir -p logs uploads static

# 暴露端口（使用环境变量）
ARG APP_PORT=8000
EXPOSE ${APP_PORT}

# 健康检查
HEALTHCHECK --interval=30s --timeout=10s --retries=3 --start-period=40s \
    CMD curl -f http://localhost:${APP_PORT}/health || exit 1

# 启动命令
CMD ["python", "app.py"]
```

#### docker-compose.yml
```yaml
version: '3.8'

services:
  app:
    build: 
      context: .
      args:
        - APP_PORT=${APP_PORT:-8000}
    container_name: ${APP_NAME:-myproject}-app
    ports:
      - "${APP_PORT:-8000}:${APP_PORT:-8000}"
    env_file:
      - .env
    environment:
      - ENV=production
    volumes:
      - ./logs:/app/logs
      - ./uploads:/app/uploads
    depends_on:
      - db
      - redis
    restart: unless-stopped
    networks:
      - app-network

  db:
    image: postgres:15
    container_name: ${APP_NAME:-myproject}-db
    environment:
      - POSTGRES_DB=${DB_NAME}
      - POSTGRES_USER=${DB_USER}
      - POSTGRES_PASSWORD=${DB_PASSWORD}
    volumes:
      - postgres_data:/var/lib/postgresql/data
      - ./init.sql:/docker-entrypoint-initdb.d/init.sql
    ports:
      - "${DB_PORT:-5432}:5432"
    restart: unless-stopped
    networks:
      - app-network

  redis:
    image: redis:7-alpine
    container_name: ${APP_NAME:-myproject}-redis
    command: redis-server --requirepass ${REDIS_PASSWORD:-}
    ports:
      - "${REDIS_PORT:-6379}:6379"
    volumes:
      - redis_data:/data
    restart: unless-stopped
    networks:
      - app-network

networks:
  app-network:
    driver: bridge

volumes:
  postgres_data:
  redis_data:
```

## 🧪 测试配置

### 测试步骤

```bash
# 1. 验证基础配置
python config.py

# 2. 测试环境切换
./switch_env.sh development
python scripts/validate_config.py

./switch_env.sh production
python scripts/validate_config.py

# 3. 测试 Docker 构建
docker-compose config
docker-compose up --build -d

# 4. 清理测试
docker-compose down -v
```

## 🔍 故障排查

### 常见问题和解决方案

1. **配置文件不存在**
   ```bash
   # 创建缺失的配置文件
   cp .env.example .env.development
   vim .env.development
   ```

2. **环境变量未生效**
   ```bash
   # 检查文件格式
   cat .env | grep -v '^#' | grep -v '^$'
   
   # 检查特殊字符
   python -c "
   with open('.env') as f:
       for i, line in enumerate(f, 1):
           if '=' in line and line.strip() and not line.startswith('#'):
               key, value = line.split('=', 1)
               print(f'Line {i}: {key.strip()} = {repr(value.strip())}')
   "
   ```

3. **配置验证失败**
   ```bash
   # 详细验证
   python -c "
   from config import config
   errors = config.validate()
   for error in errors:
       print(f'❌ {error}')
   "
   ```

4. **Docker 构建失败**
   ```bash
   # 检查 Docker 环境变量
   docker-compose config
   
   # 查看构建日志
   docker-compose build --no-cache
   ```

### 调试工具

```bash
# 配置诊断脚本
cat > scripts/diagnose.sh << 'EOF'
#!/bin/bash

echo "=== 配置诊断工具 ==="

echo -e "\n1. 检查配置文件:"
for file in .env .env.example .env.development .env.production; do
    if [ -f "$file" ]; then
        echo "✅ $file ($(wc -l < "$file") 行)"
    else
        echo "❌ $file 不存在"
    fi
done

echo -e "\n2. 检查权限:"
for file in switch_env.sh scripts/*.py; do
    if [ -f "$file" ]; then
        if [ -x "$file" ]; then
            echo "✅ $file 可执行"
        else
            echo "❌ $file 不可执行"
        fi
    fi
done

echo -e "\n3. 检查 Python 依赖:"
if python3 -c "import dotenv" 2>/dev/null; then
    echo "✅ python-dotenv 已安装"
else
    echo "❌ python-dotenv 未安装"
fi

echo -e "\n4. 当前环境变量:"
python3 -c "
import os
env_vars = ['APP_NAME', 'APP_PORT', 'ENV', 'DB_HOST']
for var in env_vars:
    value = os.getenv(var, 'NOT_SET')
    print(f'{var}: {value}')
" 2>/dev/null || echo "无法读取环境变量"

echo -e "\n=== 诊断完成 ==="
EOF

chmod +x scripts/diagnose.sh
```

## 📋 检查清单

完成设置后，请检查以下项目：

- [ ] ✅ `.env.example` 文件已创建
- [ ] ✅ 环境特定配置文件已创建
- [ ] ✅ `config.py` 配置管理模块已创建
- [ ] ✅ `switch_env.sh` 环境切换脚本已创建并可执行
- [ ] ✅ `.gitignore` 已更新
- [ ] ✅ Docker 配置文件已创建
- [ ] ✅ 验证脚本已创建
- [ ] ✅ 配置验证通过
- [ ] ✅ 环境切换功能正常
- [ ] ✅ Docker 构建成功

## 🎉 完成

恭喜！您已成功设置了基于 `.env` 的多环境配置管理方案。

### 下一步
1. 根据项目需求自定义配置项
2. 更新应用代码以使用新的配置系统
3. 设置 CI/CD 流水线
4. 配置生产环境密钥管理

### 技术支持
如有问题，请参考：
- [主要手册](README.md)
- [示例项目](../examples/)
- [常见问题](FAQ.md)