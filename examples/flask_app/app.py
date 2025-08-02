"""
Flask 应用示例
展示基于环境变量的配置管理、数据库集成、认证、API等功能
"""

from flask import Flask, jsonify, request
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from flask_jwt_extended import JWTManager, create_access_token, jwt_required, get_jwt_identity
from flask_cors import CORS
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime, timedelta
import logging
import os
import redis

# 导入配置
from config import config

# 创建 Flask 应用
app = Flask(__name__)

# 应用配置
app.config['SECRET_KEY'] = config.SECRET_KEY
app.config['SQLALCHEMY_DATABASE_URI'] = config.get_database_url()
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['JWT_SECRET_KEY'] = config.JWT_SECRET_KEY
app.config['JWT_ACCESS_TOKEN_EXPIRES'] = timedelta(hours=24)

# 初始化扩展
db = SQLAlchemy(app)
migrate = Migrate(app, db)
jwt = JWTManager(app)
CORS(app)

# Redis 连接
try:
    redis_client = redis.from_url(config.get_redis_url())
    redis_client.ping()
    app.logger.info("Redis 连接成功")
except Exception as e:
    app.logger.warning(f"Redis 连接失败: {e}")
    redis_client = None

# =================================
# 数据模型
# =================================

class User(db.Model):
    """用户模型"""
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def set_password(self, password):
        """设置密码"""
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        """验证密码"""
        return check_password_hash(self.password_hash, password)
    
    def to_dict(self):
        """转换为字典"""
        return {
            'id': self.id,
            'username': self.username,
            'email': self.email,
            'active': self.active,
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat()
        }

# =================================
# 认证相关
# =================================

@app.route('/api/auth/register', methods=['POST'])
def register():
    """用户注册"""
    try:
        data = request.get_json()
        
        # 验证必需字段
        required_fields = ['username', 'email', 'password']
        for field in required_fields:
            if not data.get(field):
                return jsonify({'error': f'{field} 是必需的'}), 400
        
        # 检查用户是否存在
        if User.query.filter_by(username=data['username']).first():
            return jsonify({'error': '用户名已存在'}), 400
        
        if User.query.filter_by(email=data['email']).first():
            return jsonify({'error': '邮箱已存在'}), 400
        
        # 创建新用户
        user = User(
            username=data['username'],
            email=data['email']
        )
        user.set_password(data['password'])
        
        db.session.add(user)
        db.session.commit()
        
        # 生成访问令牌
        access_token = create_access_token(identity=user.id)
        
        return jsonify({
            'message': '注册成功',
            'access_token': access_token,
            'user': user.to_dict()
        }), 201
        
    except Exception as e:
        app.logger.error(f"注册失败: {e}")
        return jsonify({'error': '注册失败'}), 500

@app.route('/api/auth/login', methods=['POST'])
def login():
    """用户登录"""
    try:
        data = request.get_json()
        
        # 验证必需字段
        if not data.get('username') or not data.get('password'):
            return jsonify({'error': '用户名和密码是必需的'}), 400
        
        # 查找用户
        user = User.query.filter_by(username=data['username']).first()
        
        if not user or not user.check_password(data['password']):
            return jsonify({'error': '用户名或密码错误'}), 401
        
        if not user.active:
            return jsonify({'error': '账户已被禁用'}), 401
        
        # 生成访问令牌
        access_token = create_access_token(identity=user.id)
        
        # 缓存用户信息
        if redis_client:
            try:
                redis_client.setex(
                    f"user:{user.id}", 
                    3600,  # 1小时
                    user.username
                )
            except Exception as e:
                app.logger.warning(f"缓存用户信息失败: {e}")
        
        return jsonify({
            'message': '登录成功',
            'access_token': access_token,
            'user': user.to_dict()
        }), 200
        
    except Exception as e:
        app.logger.error(f"登录失败: {e}")
        return jsonify({'error': '登录失败'}), 500

# =================================
# 用户管理 API
# =================================

@app.route('/api/users', methods=['GET'])
@jwt_required()
def get_users():
    """获取用户列表"""
    try:
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 20, type=int)
        
        # 限制每页数量
        per_page = min(per_page, 100)
        
        # 分页查询
        pagination = User.query.filter_by(active=True).paginate(
            page=page, per_page=per_page, error_out=False
        )
        
        users = [user.to_dict() for user in pagination.items]
        
        return jsonify({
            'users': users,
            'pagination': {
                'page': pagination.page,
                'pages': pagination.pages,
                'per_page': pagination.per_page,
                'total': pagination.total,
                'has_prev': pagination.has_prev,
                'has_next': pagination.has_next
            }
        }), 200
        
    except Exception as e:
        app.logger.error(f"获取用户列表失败: {e}")
        return jsonify({'error': '获取用户列表失败'}), 500

@app.route('/api/users/<int:user_id>', methods=['GET'])
@jwt_required()
def get_user(user_id):
    """获取用户详情"""
    try:
        current_user_id = get_jwt_identity()
        
        # 检查缓存
        if redis_client:
            try:
                cached_user = redis_client.get(f"user_detail:{user_id}")
                if cached_user:
                    app.logger.info(f"从缓存获取用户 {user_id}")
                    return jsonify(eval(cached_user)), 200
            except Exception as e:
                app.logger.warning(f"获取缓存失败: {e}")
        
        user = User.query.get_or_404(user_id)
        
        # 只允许用户查看自己的详细信息
        if current_user_id != user.id:
            return jsonify({'error': '权限不足'}), 403
        
        user_data = user.to_dict()
        
        # 缓存用户详情
        if redis_client:
            try:
                redis_client.setex(
                    f"user_detail:{user_id}",
                    300,  # 5分钟
                    str(user_data)
                )
            except Exception as e:
                app.logger.warning(f"缓存用户详情失败: {e}")
        
        return jsonify(user_data), 200
        
    except Exception as e:
        app.logger.error(f"获取用户详情失败: {e}")
        return jsonify({'error': '获取用户详情失败'}), 500

@app.route('/api/users/<int:user_id>', methods=['PUT'])
@jwt_required()
def update_user(user_id):
    """更新用户信息"""
    try:
        current_user_id = get_jwt_identity()
        
        # 只允许用户更新自己的信息
        if current_user_id != user_id:
            return jsonify({'error': '权限不足'}), 403
        
        user = User.query.get_or_404(user_id)
        data = request.get_json()
        
        # 可更新的字段
        updatable_fields = ['email']
        
        for field in updatable_fields:
            if field in data:
                # 检查邮箱唯一性
                if field == 'email':
                    existing_user = User.query.filter(
                        User.email == data[field],
                        User.id != user_id
                    ).first()
                    if existing_user:
                        return jsonify({'error': '邮箱已存在'}), 400
                
                setattr(user, field, data[field])
        
        user.updated_at = datetime.utcnow()
        db.session.commit()
        
        # 清除缓存
        if redis_client:
            try:
                redis_client.delete(f"user_detail:{user_id}")
            except Exception as e:
                app.logger.warning(f"清除缓存失败: {e}")
        
        return jsonify({
            'message': '更新成功',
            'user': user.to_dict()
        }), 200
        
    except Exception as e:
        app.logger.error(f"更新用户失败: {e}")
        return jsonify({'error': '更新用户失败'}), 500

# =================================
# 健康检查
# =================================

@app.route('/health', methods=['GET'])
def health_check():
    """应用健康检查"""
    try:
        return jsonify({
            'status': 'ok',
            'app': config.APP_NAME,
            'version': config.APP_VERSION,
            'environment': config.ENV,
            'timestamp': datetime.utcnow().isoformat()
        }), 200
    except Exception as e:
        return jsonify({
            'status': 'error',
            'error': str(e)
        }), 500

@app.route('/health/db', methods=['GET'])
def health_check_db():
    """数据库健康检查"""
    try:
        # 执行简单查询
        db.session.execute('SELECT 1')
        return jsonify({
            'status': 'ok',
            'database': 'connected',
            'timestamp': datetime.utcnow().isoformat()
        }), 200
    except Exception as e:
        app.logger.error(f"数据库健康检查失败: {e}")
        return jsonify({
            'status': 'error',
            'database': 'disconnected',
            'error': str(e)
        }), 500

@app.route('/health/redis', methods=['GET'])
def health_check_redis():
    """Redis 健康检查"""
    try:
        if not redis_client:
            return jsonify({
                'status': 'warning',
                'redis': 'not_configured'
            }), 200
        
        redis_client.ping()
        return jsonify({
            'status': 'ok',
            'redis': 'connected',
            'timestamp': datetime.utcnow().isoformat()
        }), 200
    except Exception as e:
        app.logger.error(f"Redis 健康检查失败: {e}")
        return jsonify({
            'status': 'error',
            'redis': 'disconnected',
            'error': str(e)
        }), 500

# =================================
# 根路由
# =================================

@app.route('/', methods=['GET'])
def index():
    """首页"""
    return jsonify({
        'message': f'欢迎使用 {config.APP_NAME}!',
        'version': config.APP_VERSION,
        'environment': config.ENV,
        'debug': config.APP_DEBUG,
        'endpoints': {
            'auth': {
                'register': '/api/auth/register',
                'login': '/api/auth/login'
            },
            'users': {
                'list': '/api/users',
                'detail': '/api/users/<id>',
                'update': '/api/users/<id>'
            },
            'health': {
                'app': '/health',
                'database': '/health/db',
                'redis': '/health/redis'
            }
        }
    }), 200

# =================================
# 错误处理
# =================================

@app.errorhandler(404)
def not_found(error):
    """404 错误处理"""
    return jsonify({'error': '资源未找到'}), 404

@app.errorhandler(500)
def internal_error(error):
    """500 错误处理"""
    app.logger.error(f"内部服务器错误: {error}")
    return jsonify({'error': '内部服务器错误'}), 500

@app.errorhandler(400)
def bad_request(error):
    """400 错误处理"""
    return jsonify({'error': '请求格式错误'}), 400

@jwt.expired_token_loader
def expired_token_callback(jwt_header, jwt_payload):
    """JWT 过期处理"""
    return jsonify({'error': '令牌已过期'}), 401

@jwt.invalid_token_loader
def invalid_token_callback(error):
    """JWT 无效处理"""
    return jsonify({'error': '令牌无效'}), 401

@jwt.unauthorized_loader
def unauthorized_callback(error):
    """未授权处理"""
    return jsonify({'error': '需要认证'}), 401

# =================================
# 日志配置
# =================================

def setup_logging():
    """配置日志"""
    if not config.APP_DEBUG:
        # 创建日志目录
        os.makedirs(config.LOG_DIR, exist_ok=True)
        
        # 配置文件日志
        file_handler = logging.FileHandler(
            os.path.join(config.LOG_DIR, 'app.log')
        )
        file_handler.setLevel(getattr(logging, config.LOG_LEVEL))
        
        # 日志格式
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
        file_handler.setFormatter(formatter)
        
        app.logger.addHandler(file_handler)
        app.logger.setLevel(getattr(logging, config.LOG_LEVEL))

# =================================
# 应用启动
# =================================

def create_tables():
    """创建数据库表"""
    with app.app_context():
        db.create_all()
        app.logger.info("数据库表创建完成")

if __name__ == '__main__':
    # 验证配置
    try:
        config.validate_and_raise()
        app.logger.info("配置验证通过")
    except Exception as e:
        print(f"配置错误: {e}")
        exit(1)
    
    # 配置日志
    setup_logging()
    
    # 创建数据库表
    create_tables()
    
    # 启动应用
    app.logger.info(f"启动 {config.APP_NAME} - 环境: {config.ENV}")
    app.run(
        host=config.APP_HOST,
        port=config.APP_PORT,
        debug=config.APP_DEBUG
    )