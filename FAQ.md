# 常见问题 (FAQ)

本文档收集了使用基于 `.env` 的多环境配置管理时遇到的常见问题和解决方案。

## 🔧 配置相关

### Q1: 为什么我的环境变量没有生效？

**A**: 可能的原因和解决方案：

1. **文件格式问题**
   ```bash
   # 检查文件格式
   cat .env | grep -v '^#' | grep -v '^$'
   
   # 确保格式正确（无空格）
   APP_PORT=8000          # ✅ 正确
   APP_PORT = 8000        # ❌ 错误
   APP_PORT= 8000         # ❌ 错误
   ```

2. **文件编码问题**
   ```bash
   # 检查文件编码
   file .env
   
   # 转换为 UTF-8
   iconv -f ISO-8859-1 -t UTF-8 .env > .env.utf8
   mv .env.utf8 .env
   ```

3. **python-dotenv 未安装**
   ```bash
   pip install python-dotenv
   ```

4. **配置文件路径错误**
   ```python
   # 确保路径正确
   from dotenv import load_dotenv
   load_dotenv('.env')  # 指定文件路径
   ```

### Q2: 如何在不同环境中使用不同的配置？

**A**: 使用环境特定的配置文件：

```bash
# 创建不同环境的配置文件
cp .env.example .env.development
cp .env.example .env.production
cp .env.example .env.testing

# 使用环境切换脚本
./switch_env.sh development
./switch_env.sh production
```

### Q3: 配置验证失败怎么办？

**A**: 逐步排查：

```bash
# 1. 检查配置文件是否存在
ls -la .env*

# 2. 验证配置格式
python -c "
import os
from dotenv import load_dotenv
load_dotenv()
print('APP_NAME:', os.getenv('APP_NAME'))
print('APP_PORT:', os.getenv('APP_PORT'))
"

# 3. 运行详细验证
python scripts/validate_config.py --verbose

# 4. 查看具体错误
python config.py
```

## 🗄️ 数据库相关

### Q4: 数据库连接失败怎么办？

**A**: 检查步骤：

1. **验证配置**
   ```bash
   python -c "from config import config; print(config.get_database_url())"
   ```

2. **测试网络连接**
   ```bash
   # PostgreSQL
   pg_isready -h localhost -p 5432
   
   # 或使用 telnet
   telnet localhost 5432
   ```

3. **检查数据库服务**
   ```bash
   # 检查 PostgreSQL 状态
   sudo systemctl status postgresql
   
   # 或使用 Docker
   docker ps | grep postgres
   ```

4. **验证用户权限**
   ```sql
   -- 登录数据库
   psql -h localhost -U username -d database_name
   
   -- 检查权限
   \du
   ```

### Q5: 如何设置数据库连接池？

**A**: 在配置中添加连接池设置：

```python
# config.py
DB_POOL_SIZE = int(os.getenv('DB_POOL_SIZE', 20))
DB_MAX_OVERFLOW = int(os.getenv('DB_MAX_OVERFLOW', 0))
DB_POOL_RECYCLE = int(os.getenv('DB_POOL_RECYCLE', 3600))

@classmethod
def get_database_config(cls):
    return {
        'url': cls.get_database_url(),
        'pool_size': cls.DB_POOL_SIZE,
        'max_overflow': cls.DB_MAX_OVERFLOW,
        'pool_recycle': cls.DB_POOL_RECYCLE,
        'pool_pre_ping': True
    }
```

## 🔒 安全相关

### Q6: 如何生成安全的密钥？

**A**: 使用以下方法生成：

```bash
# 方法1: 使用 Python
python -c "import secrets; print(secrets.token_hex(32))"

# 方法2: 使用 OpenSSL
openssl rand -hex 32

# 方法3: 使用 uuidgen
uuidgen | tr -d '-'

# 方法4: 在线生成
curl -s https://api.wordpress.org/secret-key/1.1/salt/ | head -1
```

### Q7: 生产环境有哪些安全要求？

**A**: 安全检查清单：

```bash
# 1. 验证生产环境配置
python scripts/validate_config.py production

# 2. 检查敏感信息
grep -r "dev-\|test\|example\|default" .env.production

# 3. 验证调试模式已关闭
grep "DEBUG.*false" .env.production

# 4. 检查密码强度
python -c "
from config import config
import re
password = config.DB_PASSWORD
if len(password) < 12:
    print('❌ 密码长度不足12位')
if not re.search(r'[A-Z]', password):
    print('❌ 密码缺少大写字母')
if not re.search(r'[a-z]', password):
    print('❌ 密码缺少小写字母')
if not re.search(r'[0-9]', password):
    print('❌ 密码缺少数字')
if not re.search(r'[!@#$%^&*]', password):
    print('❌ 密码缺少特殊字符')
"
```

### Q8: 如何保护 .env 文件？

**A**: 采取以下措施：

```bash
# 1. 设置正确的文件权限
chmod 600 .env
chmod 600 .env.production

# 2. 确保 .env 在 .gitignore 中
echo ".env" >> .gitignore
echo ".env.local" >> .gitignore
echo ".env.*.local" >> .gitignore

# 3. 使用密钥管理服务（生产环境）
# AWS Secrets Manager, Azure Key Vault, HashiCorp Vault
```

## 🐳 Docker 相关

### Q9: Docker 构建失败怎么办？

**A**: 常见问题排查：

1. **检查 Dockerfile 语法**
   ```bash
   docker build --no-cache -t myapp .
   ```

2. **验证环境变量传递**
   ```bash
   # 检查 docker-compose.yml
   docker-compose config
   
   # 查看环境变量
   docker-compose run app env | grep APP_
   ```

3. **查看构建日志**
   ```bash
   docker-compose build --no-cache
   docker-compose logs app
   ```

4. **进入容器调试**
   ```bash
   docker-compose run app bash
   ```

### Q10: 容器内无法访问环境变量？

**A**: 检查配置：

```dockerfile
# Dockerfile 中添加
ENV PYTHONUNBUFFERED=1
COPY .env .
```

```yaml
# docker-compose.yml 中配置
services:
  app:
    env_file:
      - .env
    environment:
      - ENV=production
```

## 🚀 部署相关

### Q11: 端口冲突怎么解决？

**A**: 解决步骤：

```bash
# 1. 查看端口占用
netstat -tlnp | grep :8000
lsof -i :8000

# 2. 修改端口配置
vim .env  # 修改 APP_PORT=8001

# 3. 或者停止占用端口的进程
sudo kill -9 <PID>

# 4. 使用环境切换
./switch_env.sh development  # 自动使用不同端口
```

### Q12: 如何进行零停机部署？

**A**: 部署策略：

```bash
# 1. 蓝绿部署
docker-compose -f docker-compose.blue.yml up -d
# 测试新版本
docker-compose -f docker-compose.green.yml up -d
# 切换流量

# 2. 滚动更新
docker-compose up -d --scale app=3
docker-compose up -d --no-deps app

# 3. 使用负载均衡器
# nginx, haproxy, traefik
```

### Q13: 如何监控应用健康状态？

**A**: 添加健康检查：

```python
# 在应用中添加健康检查端点
@app.route('/health')
def health_check():
    return {
        'status': 'ok',
        'timestamp': datetime.utcnow().isoformat(),
        'version': config.APP_VERSION
    }
```

```dockerfile
# Dockerfile 中添加健康检查
HEALTHCHECK --interval=30s --timeout=10s --retries=3 \
    CMD curl -f http://localhost:${APP_PORT}/health || exit 1
```

## 🔧 开发相关

### Q14: 如何在团队中共享配置？

**A**: 最佳实践：

```bash
# 1. 提供完整的 .env.example
cp .env .env.example
# 移除敏感信息，保留结构

# 2. 文档化配置说明
cat > CONFIG.md << EOF
# 配置说明

## 必需配置
- APP_NAME: 应用名称
- DB_PASSWORD: 数据库密码（至少12位）
- SECRET_KEY: 应用密钥（32位随机字符串）

## 可选配置
- APP_PORT: 应用端口（默认8000）
- LOG_LEVEL: 日志级别（默认INFO）
EOF

# 3. 提供初始化脚本
./init_project.sh TeamProject flask
```

### Q15: 如何调试配置问题？

**A**: 调试工具：

```bash
# 1. 查看当前配置
python -c "from config import config; config.print_debug_info()"

# 2. 比较不同环境
python scripts/validate_config.py development
python scripts/validate_config.py production

# 3. 检查配置差异
diff .env.development .env.production

# 4. 使用详细模式
python scripts/validate_config.py --verbose

# 5. 生成配置报告
python scripts/validate_config.py --report config_report.json
```

## 📊 性能相关

### Q16: 如何优化配置加载性能？

**A**: 优化方法：

```python
# 1. 缓存配置
class Config:
    _cache = {}
    
    @classmethod
    def get_cached_value(cls, key, default=None):
        if key not in cls._cache:
            cls._cache[key] = os.getenv(key, default)
        return cls._cache[key]

# 2. 延迟加载
from functools import lru_cache

@lru_cache(maxsize=None)
def get_database_url():
    return f"postgresql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"

# 3. 使用配置类
class ProductionConfig(Config):
    DEBUG = False
    CACHE_TIMEOUT = 3600
```

### Q17: 大量配置项如何管理？

**A**: 分层管理：

```python
# config.py
class BaseConfig:
    """基础配置"""
    pass

class DatabaseConfig(BaseConfig):
    """数据库配置"""
    pass

class CacheConfig(BaseConfig):
    """缓存配置"""
    pass

class Config(DatabaseConfig, CacheConfig):
    """主配置类"""
    pass
```

## 🧪 测试相关

### Q18: 如何测试不同环境的配置？

**A**: 测试策略：

```python
# tests/test_config.py
import pytest
import os
from config import Config

class TestConfig:
    def test_development_config(self):
        os.environ['ENV'] = 'development'
        config = Config()
        assert config.APP_DEBUG == True
    
    def test_production_config(self):
        os.environ['ENV'] = 'production'
        config = Config()
        assert config.APP_DEBUG == False
    
    @pytest.mark.parametrize("env,expected_debug", [
        ('development', True),
        ('production', False),
        ('testing', True)
    ])
    def test_env_configs(self, env, expected_debug):
        os.environ['ENV'] = env
        config = Config()
        assert config.APP_DEBUG == expected_debug
```

## 🛠️ 维护相关

### Q19: 如何升级配置系统？

**A**: 升级步骤：

```bash
# 1. 备份当前配置
cp .env .env.backup.$(date +%Y%m%d)

# 2. 更新模板
cp docs/init/templates/config.py.template config.py.new
cp docs/init/templates/env.template .env.example.new

# 3. 迁移配置
python scripts/migrate_config.py .env.backup config.py.new

# 4. 验证新配置
python config.py.new

# 5. 应用更新
mv config.py.new config.py
mv .env.example.new .env.example
```

### Q20: 如何处理配置版本兼容性？

**A**: 版本管理：

```python
# config.py
CONFIG_VERSION = "2.0.0"

class ConfigMigrator:
    @staticmethod
    def migrate_v1_to_v2(old_config):
        """从 v1 迁移到 v2"""
        new_config = old_config.copy()
        
        # 重命名配置项
        if 'OLD_PORT' in new_config:
            new_config['APP_PORT'] = new_config.pop('OLD_PORT')
        
        # 添加新配置项
        new_config.setdefault('NEW_FEATURE_ENABLED', 'false')
        
        return new_config
```

## 📞 获取帮助

如果您遇到其他问题：

1. **查看详细文档**：`docs/init/README.md`
2. **查看设置指南**：`docs/init/SETUP_GUIDE.md`
3. **查看示例项目**：`docs/init/examples/`
4. **运行诊断工具**：`scripts/diagnose.sh`
5. **提交 Issue**：在项目仓库中提交问题

---

**提示**：如果本 FAQ 没有覆盖您的问题，请告诉我们，我们会及时补充！