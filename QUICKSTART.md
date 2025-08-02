# 快速开始指南

本指南帮助您在 5 分钟内为新项目设置基于 `.env` 的多环境配置管理。

## 🚀 一键初始化

### 方法一：使用初始化脚本（推荐）

```bash
# 进入新项目目录
mkdir my-new-project && cd my-new-project

# 复制初始化脚本
cp /path/to/docs/init/scripts/init_project.sh .

# 运行初始化
./init_project.sh MyProject flask  # Flask 项目
# 或
./init_project.sh MyAPI fastapi    # FastAPI 项目
# 或
./init_project.sh MyApp django     # Django 项目
```

### 方法二：手动设置

```bash
# 1. 复制模板文件
cp docs/init/templates/env.template .env.example
cp docs/init/templates/config.py.template config.py
cp docs/init/templates/switch_env.sh.template switch_env.sh

# 2. 创建环境配置
cp .env.example .env
cp .env.example .env.development
cp .env.example .env.production

# 3. 设置权限
chmod +x switch_env.sh

# 4. 安装依赖
pip install python-dotenv
```

## ⚙️ 配置项目

### 1. 编辑配置文件

```bash
vim .env
```

必需配置项：
```bash
# 项目基本信息
APP_NAME=MyProject
APP_PORT=8000

# 数据库配置
DB_HOST=localhost
DB_NAME=myproject
DB_USER=username
DB_PASSWORD=your_secure_password

# 安全配置
SECRET_KEY=your_secret_key_here
```

### 2. 验证配置

```bash
python config.py
```

### 3. 环境切换

```bash
# 开发环境
./switch_env.sh development

# 生产环境
./switch_env.sh production
```

## 🔧 框架集成

### Flask 集成

```python
# app.py
from flask import Flask
from config import config

app = Flask(__name__)
app.config['SECRET_KEY'] = config.SECRET_KEY

if __name__ == '__main__':
    config.validate_and_raise()
    app.run(
        host=config.APP_HOST,
        port=config.APP_PORT,
        debug=config.APP_DEBUG
    )
```

### FastAPI 集成

```python
# app.py
from fastapi import FastAPI
from config import config

app = FastAPI(
    title=config.APP_NAME,
    version=config.APP_VERSION
)

if __name__ == "__main__":
    import uvicorn
    config.validate_and_raise()
    uvicorn.run(
        app,
        host=config.APP_HOST,
        port=config.APP_PORT
    )
```

### Django 集成

```python
# settings.py
from config import config

DEBUG = config.APP_DEBUG
SECRET_KEY = config.SECRET_KEY
ALLOWED_HOSTS = ['localhost', '127.0.0.1']

DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'HOST': config.DB_HOST,
        'NAME': config.DB_NAME,
        'USER': config.DB_USER,
        'PASSWORD': config.DB_PASSWORD,
    }
}
```

## 🐳 Docker 部署

### 1. 创建 Docker 配置

```bash
# 复制 Docker 模板
cp docs/init/templates/Dockerfile.template Dockerfile
cp docs/init/templates/docker-compose.yml.template docker-compose.yml
```

### 2. 启动服务

```bash
# 开发环境
docker-compose -f docker-compose.yml -f docker-compose.dev.yml up

# 生产环境
docker-compose up -d --build
```

## 📝 常用命令

```bash
# 环境管理
./switch_env.sh development          # 切换到开发环境
./switch_env.sh production           # 切换到生产环境
./switch_env.sh testing              # 切换到测试环境

# 配置验证
python config.py                     # 验证当前配置
python scripts/validate_config.py   # 详细验证
python scripts/validate_config.py production  # 验证特定环境

# 配置信息
python -c "from config import config; config.print_debug_info()"

# Docker 操作
docker-compose up --build            # 构建并启动
docker-compose ps                    # 查看服务状态
docker-compose logs -f app           # 查看应用日志
```

## 🛠️ 开发工作流

### 1. 日常开发

```bash
# 切换到开发环境
./switch_env.sh development

# 启动应用
python app.py

# 或使用 Docker
docker-compose -f docker-compose.yml -f docker-compose.dev.yml up
```

### 2. 测试环境

```bash
# 切换到测试环境
./switch_env.sh testing

# 运行测试
python -m pytest

# 验证配置
python scripts/validate_config.py testing
```

### 3. 生产部署

```bash
# 切换到生产环境
./switch_env.sh production

# 验证配置
python config.py

# 部署
docker-compose up -d --build
```

## 🔒 安全检查

### 生产环境部署前检查清单

- [ ] 修改默认密码和密钥
- [ ] 关闭调试模式 (`APP_DEBUG=false`)
- [ ] 设置强密码
- [ ] 配置 HTTPS
- [ ] 设置防火墙规则
- [ ] 验证环境变量
- [ ] 测试数据库连接
- [ ] 检查文件权限

### 验证命令

```bash
# 安全验证
python scripts/validate_config.py production

# 检查敏感信息
grep -r "password\|secret\|key" .env* | grep -v "your-"
```

## 📚 示例项目

查看完整的示例项目：

- **Flask 示例**: `docs/init/examples/flask_app/`
- **FastAPI 示例**: `docs/init/examples/fastapi_app/`
- **Django 示例**: `docs/init/examples/django_app/`

每个示例都包含：
- 完整的应用代码
- 数据库集成
- API 端点
- 认证系统
- Docker 配置
- 测试用例

## 🆘 故障排查

### 常见问题

1. **配置文件不存在**
   ```bash
   cp .env.example .env
   ```

2. **端口被占用**
   ```bash
   # 修改端口
   vim .env  # 修改 APP_PORT
   ```

3. **数据库连接失败**
   ```bash
   # 检查配置
   python -c "from config import config; print(config.get_database_url())"
   ```

4. **依赖包缺失**
   ```bash
   pip install python-dotenv
   ```

### 获取帮助

- 查看详细文档：`docs/init/README.md`
- 查看设置指南：`docs/init/SETUP_GUIDE.md`
- 查看示例项目：`docs/init/examples/`

## 🎯 下一步

1. 根据项目需求自定义配置项
2. 集成数据库和缓存
3. 添加认证和权限系统
4. 设置 CI/CD 流水线
5. 配置监控和日志
6. 优化性能和安全

---

🎉 **恭喜！您已完成项目初始化设置。**

现在您可以：
- 使用统一的配置管理
- 轻松切换不同环境
- 快速部署到容器
- 享受标准化的开发体验