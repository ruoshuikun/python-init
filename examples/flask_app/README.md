# Flask 应用示例

这是一个完整的 Flask 应用示例，展示如何使用基于 `.env` 的多环境配置管理。

## 特性

- ✅ 基于环境变量的配置管理
- ✅ 多环境支持（开发/测试/生产）
- ✅ 数据库集成（PostgreSQL）
- ✅ Redis 缓存
- ✅ JWT 认证
- ✅ API 文档
- ✅ 日志管理
- ✅ Docker 部署
- ✅ 健康检查
- ✅ 错误处理

## 快速开始

### 1. 初始化项目

```bash
# 使用初始化脚本
./init_project.sh MyFlaskApp flask

# 或手动初始化
cp -r docs/init/examples/flask_app/* .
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
# 开发环境
python app.py

# 生产环境
gunicorn --config gunicorn_config.py app:app
```

## 项目结构

```
flask_app/
├── app.py                  # 主应用文件
├── config.py              # 配置管理
├── requirements.txt       # 依赖包
├── models.py              # 数据模型
├── auth.py                # 认证模块
├── api/                   # API 路由
│   ├── __init__.py
│   ├── users.py
│   └── health.py
├── utils/                 # 工具函数
│   ├── __init__.py
│   ├── logger.py
│   └── cache.py
├── migrations/            # 数据库迁移
├── tests/                 # 测试文件
├── .env.example          # 配置模板
├── switch_env.sh         # 环境切换
├── docker-compose.yml    # Docker 配置
└── Dockerfile           # Docker 镜像
```

## API 端点

### 认证
- `POST /api/auth/login` - 用户登录
- `POST /api/auth/register` - 用户注册
- `POST /api/auth/refresh` - 刷新令牌

### 用户管理
- `GET /api/users` - 获取用户列表
- `GET /api/users/<id>` - 获取用户详情
- `PUT /api/users/<id>` - 更新用户信息
- `DELETE /api/users/<id>` - 删除用户

### 健康检查
- `GET /health` - 应用健康状态
- `GET /health/db` - 数据库连接状态
- `GET /health/redis` - Redis 连接状态

## 环境管理

### 切换环境

```bash
# 开发环境
./switch_env.sh development

# 生产环境
./switch_env.sh production

# 测试环境
./switch_env.sh testing
```

### 验证配置

```bash
# 验证当前配置
python config.py

# 验证特定环境
python scripts/validate_config.py production
```

## 数据库管理

### 初始化数据库

```bash
# 创建数据库表
python -c "from app import db; db.create_all()"

# 或使用迁移
flask db init
flask db migrate -m "Initial migration"
flask db upgrade
```

### 数据库迁移

```bash
# 生成迁移文件
flask db migrate -m "Add new table"

# 应用迁移
flask db upgrade

# 回滚迁移
flask db downgrade
```

## Docker 部署

### 开发环境

```bash
# 启动开发环境
docker-compose -f docker-compose.yml -f docker-compose.dev.yml up

# 查看日志
docker-compose logs -f app
```

### 生产环境

```bash
# 构建并启动
docker-compose up -d --build

# 查看状态
docker-compose ps

# 扩容
docker-compose up -d --scale app=3
```

## 监控和日志

### 日志查看

```bash
# 应用日志
tail -f logs/app.log

# 错误日志
tail -f logs/error.log

# Docker 日志
docker-compose logs -f
```

### 健康检查

```bash
# 检查应用状态
curl http://localhost:8000/health

# 检查数据库
curl http://localhost:8000/health/db

# 检查 Redis
curl http://localhost:8000/health/redis
```

## 测试

### 运行测试

```bash
# 运行所有测试
python -m pytest

# 运行特定测试
python -m pytest tests/test_auth.py

# 生成覆盖率报告
python -m pytest --cov=app --cov-report=html
```

### API 测试

```bash
# 注册用户
curl -X POST http://localhost:8000/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{"username":"test","email":"test@example.com","password":"password123"}'

# 登录
curl -X POST http://localhost:8000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username":"test","password":"password123"}'
```

## 性能优化

### 缓存配置

```python
# Redis 缓存
from utils.cache import cache

@cache.memoize(timeout=300)
def get_user_profile(user_id):
    return User.query.get(user_id)
```

### 数据库优化

```python
# 查询优化
users = User.query.options(
    joinedload(User.profile),
    joinedload(User.roles)
).filter(User.active == True).all()

# 分页
users = User.query.paginate(
    page=page, per_page=20, error_out=False
)
```

## 安全配置

### JWT 配置

```bash
# 生成强密码
JWT_SECRET_KEY=$(python -c 'import secrets; print(secrets.token_hex(32))')
```

### CORS 配置

```python
from flask_cors import CORS

CORS(app, origins=['https://yourdomain.com'])
```

## 部署清单

生产环境部署前检查：

- [ ] 配置生产环境变量
- [ ] 设置强密码和密钥
- [ ] 关闭调试模式
- [ ] 配置 SSL 证书
- [ ] 设置防火墙规则
- [ ] 配置日志轮转
- [ ] 设置监控告警
- [ ] 数据库备份策略
- [ ] 负载均衡配置
- [ ] CDN 配置

## 故障排查

### 常见问题

1. **数据库连接失败**
   ```bash
   # 检查数据库配置
   python -c "from config import config; print(config.get_database_url())"
   
   # 测试连接
   python -c "from app import db; db.engine.execute('SELECT 1')"
   ```

2. **Redis 连接失败**
   ```bash
   # 检查 Redis 配置
   python -c "from config import config; print(config.get_redis_url())"
   ```

3. **端口被占用**
   ```bash
   # 查看端口占用
   netstat -tlnp | grep :8000
   
   # 修改端口
   ./switch_env.sh development
   vim .env  # 修改 APP_PORT
   ```

## 扩展功能

### 添加新的 API 端点

1. 在 `api/` 目录下创建新模块
2. 注册路由到主应用
3. 添加相应的测试
4. 更新 API 文档

### 集成新的服务

1. 在 `config.py` 中添加配置
2. 在 `.env.example` 中添加环境变量
3. 创建相应的工具模块
4. 添加健康检查端点

## 贡献指南

1. Fork 项目
2. 创建功能分支
3. 提交更改
4. 推送到分支
5. 创建 Pull Request

更多信息请参考 [主要手册](../../README.md)。