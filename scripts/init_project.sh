#!/bin/bash

# =================================
# 项目初始化脚本
# =================================
# 用法: ./init_project.sh [PROJECT_NAME] [PROJECT_TYPE]
# 版本: 2.0.0

set -e

# =================================
# 变量定义
# =================================
PROJECT_NAME=${1:-"MyProject"}
PROJECT_TYPE=${2:-"flask"}  # flask, fastapi, django
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
TEMPLATES_DIR="$(dirname "$SCRIPT_DIR")/templates"
CURRENT_DIR="$(pwd)"

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
PURPLE='\033[0;35m'
CYAN='\033[0;36m'
NC='\033[0m' # No Color

# =================================
# 日志函数
# =================================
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

log_step() {
    echo -e "${CYAN}[STEP]${NC} $1"
}

# =================================
# 帮助信息
# =================================
show_help() {
    echo -e "${CYAN}项目初始化工具${NC}"
    echo ""
    echo "用法: $0 [PROJECT_NAME] [PROJECT_TYPE] [OPTIONS]"
    echo ""
    echo "参数:"
    echo "  PROJECT_NAME      - 项目名称（默认：MyProject）"
    echo "  PROJECT_TYPE      - 项目类型（flask|fastapi|django，默认：flask）"
    echo ""
    echo "选项:"
    echo "  -h, --help        - 显示此帮助信息"
    echo "  -f, --force       - 强制覆盖现有文件"
    echo "  -d, --dry-run     - 仅显示将要执行的操作"
    echo "  -v, --verbose     - 显示详细输出"
    echo ""
    echo "示例:"
    echo "  $0 MyAPI flask    - 创建 Flask 项目"
    echo "  $0 FastApp fastapi - 创建 FastAPI 项目"
    echo "  $0 WebApp django  - 创建 Django 项目"
}

# =================================
# 参数解析
# =================================
FORCE=false
DRY_RUN=false
VERBOSE=false

while [[ $# -gt 0 ]]; do
    case $1 in
        -h|--help)
            show_help
            exit 0
            ;;
        -f|--force)
            FORCE=true
            shift
            ;;
        -d|--dry-run)
            DRY_RUN=true
            shift
            ;;
        -v|--verbose)
            VERBOSE=true
            shift
            ;;
        *)
            # 位置参数
            if [ -z "$PROJECT_NAME_SET" ]; then
                PROJECT_NAME=$1
                PROJECT_NAME_SET=true
            elif [ -z "$PROJECT_TYPE_SET" ]; then
                PROJECT_TYPE=$1
                PROJECT_TYPE_SET=true
            else
                log_error "未知参数: $1"
                show_help
                exit 1
            fi
            shift
            ;;
    esac
done

# =================================
# 验证函数
# =================================
validate_project_name() {
    if [[ ! "$PROJECT_NAME" =~ ^[a-zA-Z][a-zA-Z0-9_-]*$ ]]; then
        log_error "项目名称格式无效: $PROJECT_NAME"
        log_info "项目名称必须以字母开头，只能包含字母、数字、下划线和连字符"
        exit 1
    fi
}

validate_project_type() {
    case $PROJECT_TYPE in
        flask|fastapi|django)
            ;;
        *)
            log_error "不支持的项目类型: $PROJECT_TYPE"
            log_info "支持的项目类型: flask, fastapi, django"
            exit 1
            ;;
    esac
}

validate_templates_dir() {
    if [ ! -d "$TEMPLATES_DIR" ]; then
        log_error "模板目录不存在: $TEMPLATES_DIR"
        exit 1
    fi
}

# =================================
# 检查现有文件
# =================================
check_existing_files() {
    local files_to_check=(
        ".env"
        ".env.example"
        "config.py"
        "switch_env.sh"
        "docker-compose.yml"
        "Dockerfile"
    )
    
    local existing_files=()
    
    for file in "${files_to_check[@]}"; do
        if [ -f "$file" ]; then
            existing_files+=("$file")
        fi
    done
    
    if [ ${#existing_files[@]} -gt 0 ] && [ "$FORCE" = "false" ]; then
        log_warning "以下文件已存在，将被覆盖:"
        for file in "${existing_files[@]}"; do
            echo "  - $file"
        done
        
        echo -n "继续吗? [y/N]: "
        read -r response
        
        case $response in
            [yY][eE][sS]|[yY])
                ;;
            *)
                log_info "用户取消操作"
                exit 0
                ;;
        esac
    fi
}

# =================================
# 执行操作函数
# =================================
execute_command() {
    local cmd="$1"
    local description="$2"
    
    if [ "$VERBOSE" = "true" ]; then
        log_info "执行: $cmd"
    fi
    
    if [ "$DRY_RUN" = "true" ]; then
        echo "[DRY-RUN] $description: $cmd"
    else
        eval "$cmd"
    fi
}

# =================================
# 复制并自定义模板文件
# =================================
copy_and_customize_template() {
    local template_file="$1"
    local target_file="$2"
    local description="$3"
    
    if [ ! -f "$TEMPLATES_DIR/$template_file" ]; then
        log_warning "模板文件不存在: $template_file"
        return 1
    fi
    
    log_info "$description"
    
    if [ "$DRY_RUN" = "false" ]; then
        # 复制文件并进行变量替换
        sed -e "s/MyProject/$PROJECT_NAME/g" \
            -e "s/myproject/$(echo "$PROJECT_NAME" | tr '[:upper:]' '[:lower:]')/g" \
            "$TEMPLATES_DIR/$template_file" > "$target_file"
        
        # 设置适当的权限
        if [[ "$target_file" == *.sh ]]; then
            chmod +x "$target_file"
        fi
    else
        echo "[DRY-RUN] 复制并自定义 $template_file -> $target_file"
    fi
}

# =================================
# 创建环境配置文件
# =================================
create_env_files() {
    log_step "创建环境配置文件"
    
    # 创建 .env.example
    copy_and_customize_template "env.template" ".env.example" "创建 .env.example"
    
    # 创建不同环境的配置文件
    local environments=("development" "production" "testing")
    
    for env in "${environments[@]}"; do
        local env_file=".env.$env"
        
        if [ "$DRY_RUN" = "false" ]; then
            cp ".env.example" "$env_file"
            
            # 根据环境调整配置
            case $env in
                "development")
                    sed -i 's/ENV=development/ENV=development/' "$env_file"
                    sed -i 's/APP_DEBUG=true/APP_DEBUG=true/' "$env_file"
                    sed -i 's/APP_PORT=8000/APP_PORT=8000/' "$env_file"
                    ;;
                "production")
                    sed -i 's/ENV=development/ENV=production/' "$env_file"
                    sed -i 's/APP_DEBUG=true/APP_DEBUG=false/' "$env_file"
                    sed -i 's/APP_PORT=8000/APP_PORT=80/' "$env_file"
                    ;;
                "testing")
                    sed -i 's/ENV=development/ENV=testing/' "$env_file"
                    sed -i 's/APP_DEBUG=true/APP_DEBUG=true/' "$env_file"
                    sed -i 's/APP_PORT=8000/APP_PORT=8001/' "$env_file"
                    ;;
            esac
            
            log_success "创建 $env_file"
        else
            echo "[DRY-RUN] 创建 $env_file"
        fi
    done
    
    # 创建默认的 .env 文件
    if [ "$DRY_RUN" = "false" ]; then
        cp ".env.example" ".env"
        log_success "创建 .env"
    else
        echo "[DRY-RUN] 创建 .env"
    fi
}

# =================================
# 创建配置管理模块
# =================================
create_config_module() {
    log_step "创建配置管理模块"
    copy_and_customize_template "config.py.template" "config.py" "创建 config.py"
}

# =================================
# 创建环境切换脚本
# =================================
create_switch_script() {
    log_step "创建环境切换脚本"
    copy_and_customize_template "switch_env.sh.template" "switch_env.sh" "创建 switch_env.sh"
}

# =================================
# 创建 Docker 配置
# =================================
create_docker_config() {
    log_step "创建 Docker 配置"
    
    copy_and_customize_template "Dockerfile.template" "Dockerfile" "创建 Dockerfile"
    copy_and_customize_template "docker-compose.yml.template" "docker-compose.yml" "创建 docker-compose.yml"
    
    # 创建开发环境的 docker-compose 覆盖文件
    if [ "$DRY_RUN" = "false" ]; then
        cat > docker-compose.dev.yml << EOF
version: '3.8'

services:
  app:
    build:
      args:
        - BUILD_ENV=development
    environment:
      - ENV=development
      - APP_DEBUG=true
    volumes:
      - .:/app:cached
      - /app/__pycache__
    command: python -m flask run --host=0.0.0.0 --port=\${APP_PORT:-8000} --debug

  db:
    ports:
      - "\${DB_PORT:-5432}:5432"

  redis:
    ports:
      - "\${REDIS_PORT:-6379}:6379"
EOF
        log_success "创建 docker-compose.dev.yml"
    else
        echo "[DRY-RUN] 创建 docker-compose.dev.yml"
    fi
}

# =================================
# 创建项目特定文件
# =================================
create_project_files() {
    log_step "创建项目特定文件"
    
    case $PROJECT_TYPE in
        flask)
            create_flask_files
            ;;
        fastapi)
            create_fastapi_files
            ;;
        django)
            create_django_files
            ;;
    esac
}

create_flask_files() {
    if [ "$DRY_RUN" = "false" ]; then
        # 创建 Flask 应用文件
        cat > app.py << EOF
from flask import Flask
from config import config

app = Flask(__name__)
app.config['SECRET_KEY'] = config.SECRET_KEY

@app.route('/')
def hello():
    return f"Hello from {config.APP_NAME}!"

@app.route('/health')
def health():
    return {"status": "ok", "app": config.APP_NAME, "version": config.APP_VERSION}

if __name__ == '__main__':
    # 验证配置
    try:
        config.validate_and_raise()
    except Exception as e:
        print(f"配置错误: {e}")
        exit(1)
    
    app.run(
        host=config.APP_HOST,
        port=config.APP_PORT,
        debug=config.APP_DEBUG
    )
EOF

        # 创建 requirements.txt
        cat > requirements.txt << EOF
Flask==2.3.3
python-dotenv==1.0.0
gunicorn==21.2.0
Werkzeug==2.3.7
EOF

        # 创建 gunicorn 配置
        cat > gunicorn_config.py << EOF
from config import config

bind = f"0.0.0.0:{config.APP_PORT}"
workers = config.WORKER_PROCESSES
worker_class = config.WORKER_CLASS
timeout = config.TIMEOUT
keepalive = config.KEEPALIVE
max_requests = config.MAX_REQUESTS
max_requests_jitter = config.MAX_REQUESTS_JITTER
EOF
        
        log_success "创建 Flask 项目文件"
    else
        echo "[DRY-RUN] 创建 Flask 项目文件"
    fi
}

create_fastapi_files() {
    if [ "$DRY_RUN" = "false" ]; then
        # 创建 FastAPI 应用文件
        cat > app.py << EOF
from fastapi import FastAPI
from config import config
import uvicorn

app = FastAPI(
    title=config.APP_NAME,
    version=config.APP_VERSION,
    debug=config.APP_DEBUG
)

@app.get("/")
async def hello():
    return {"message": f"Hello from {config.APP_NAME}!"}

@app.get("/health")
async def health():
    return {"status": "ok", "app": config.APP_NAME, "version": config.APP_VERSION}

if __name__ == "__main__":
    # 验证配置
    try:
        config.validate_and_raise()
    except Exception as e:
        print(f"配置错误: {e}")
        exit(1)
    
    uvicorn.run(
        app,
        host=config.APP_HOST,
        port=config.APP_PORT,
        debug=config.APP_DEBUG
    )
EOF

        # 创建 requirements.txt
        cat > requirements.txt << EOF
fastapi==0.104.1
uvicorn[standard]==0.24.0
python-dotenv==1.0.0
pydantic==2.5.0
EOF
        
        log_success "创建 FastAPI 项目文件"
    else
        echo "[DRY-RUN] 创建 FastAPI 项目文件"
    fi
}

create_django_files() {
    if [ "$DRY_RUN" = "false" ]; then
        # 创建 Django 管理文件
        cat > manage.py << EOF
#!/usr/bin/env python
import os
import sys
from config import config

if __name__ == '__main__':
    # 验证配置
    try:
        config.validate_and_raise()
    except Exception as e:
        print(f"配置错误: {e}")
        exit(1)
    
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'settings')
    
    try:
        from django.core.management import execute_from_command_line
    except ImportError as exc:
        raise ImportError(
            "Couldn't import Django. Are you sure it's installed and "
            "available on your PYTHONPATH environment variable? Did you "
            "forget to activate a virtual environment?"
        ) from exc
    execute_from_command_line(sys.argv)
EOF

        # 创建 requirements.txt
        cat > requirements.txt << EOF
Django==4.2.7
python-dotenv==1.0.0
gunicorn==21.2.0
psycopg2-binary==2.9.9
EOF
        
        chmod +x manage.py
        log_success "创建 Django 项目文件"
    else
        echo "[DRY-RUN] 创建 Django 项目文件"
    fi
}

# =================================
# 创建其他必要文件
# =================================
create_additional_files() {
    log_step "创建其他必要文件"
    
    # 创建 .gitignore
    if [ "$DRY_RUN" = "false" ]; then
        cat > .gitignore << EOF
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

# Python
__pycache__/
*.py[cod]
*\$py.class
*.so
.Python
build/
develop-eggs/
dist/
downloads/
eggs/
.eggs/
lib/
lib64/
parts/
sdist/
var/
wheels/
*.egg-info/
.installed.cfg
*.egg

# 虚拟环境
venv/
env/
ENV/

# IDE
.vscode/
.idea/
*.swp
*.swo

# 日志文件
logs/
*.log

# 上传文件
uploads/
temp/

# 缓存文件
.cache/

# 系统文件
.DS_Store
Thumbs.db

# 数据库
*.db
*.sqlite3

# 项目特定
static/
media/
EOF
        log_success "创建 .gitignore"
        
        # 创建基础目录
        mkdir -p logs uploads static temp
        log_success "创建基础目录"
        
        # 创建 README.md
        cat > README.md << EOF
# $PROJECT_NAME

基于环境变量的 $PROJECT_TYPE 项目。

## 快速开始

### 1. 安装依赖

\`\`\`bash
pip install -r requirements.txt
\`\`\`

### 2. 配置环境

\`\`\`bash
# 复制配置模板
cp .env.example .env

# 编辑配置
vim .env
\`\`\`

### 3. 启动应用

\`\`\`bash
# 开发环境
python app.py

# 生产环境
gunicorn --config gunicorn_config.py app:app
\`\`\`

### 4. Docker 部署

\`\`\`bash
# 开发环境
docker-compose -f docker-compose.yml -f docker-compose.dev.yml up

# 生产环境
docker-compose up -d
\`\`\`

## 环境管理

### 切换环境

\`\`\`bash
# 切换到开发环境
./switch_env.sh development

# 切换到生产环境
./switch_env.sh production
\`\`\`

### 验证配置

\`\`\`bash
python config.py
\`\`\`

## 项目结构

\`\`\`
$PROJECT_NAME/
├── app.py              # 主应用文件
├── config.py           # 配置管理
├── requirements.txt    # Python 依赖
├── .env.example        # 配置模板
├── switch_env.sh       # 环境切换脚本
├── docker-compose.yml  # Docker 配置
└── Dockerfile         # Docker 镜像
\`\`\`

## 配置说明

主要配置项请参考 \`.env.example\` 文件中的注释。

## 开发指南

1. 修改配置后运行 \`python config.py\` 验证
2. 使用 \`./switch_env.sh\` 切换环境
3. 开发时使用 \`docker-compose.dev.yml\` 实现热重载

## 部署指南

1. 配置生产环境变量
2. 使用 Docker Compose 部署
3. 配置反向代理和 SSL

EOF
        log_success "创建 README.md"
    else
        echo "[DRY-RUN] 创建额外文件"
    fi
}

# =================================
# 验证安装
# =================================
verify_installation() {
    log_step "验证安装"
    
    if [ "$DRY_RUN" = "true" ]; then
        echo "[DRY-RUN] 跳过验证"
        return 0
    fi
    
    # 检查 Python
    if command -v python3 &> /dev/null; then
        log_success "Python 3 已安装"
        
        # 验证配置
        if python3 config.py &> /dev/null; then
            log_success "配置验证通过"
        else
            log_warning "配置验证失败，请检查 .env 文件"
        fi
    else
        log_warning "Python 3 未安装"
    fi
    
    # 检查 Docker
    if command -v docker &> /dev/null; then
        log_success "Docker 已安装"
        
        if command -v docker-compose &> /dev/null; then
            log_success "Docker Compose 已安装"
        else
            log_warning "Docker Compose 未安装"
        fi
    else
        log_warning "Docker 未安装"
    fi
}

# =================================
# 显示完成信息
# =================================
show_completion_info() {
    echo ""
    log_success "项目初始化完成！"
    echo ""
    
    log_info "接下来的步骤:"
    echo "1. 编辑 .env 文件配置项目"
    echo "2. 安装依赖: pip install -r requirements.txt"
    echo "3. 验证配置: python config.py"
    echo "4. 启动应用: python app.py"
    echo ""
    
    log_info "有用的命令:"
    echo "• 切换环境: ./switch_env.sh [development|production|testing]"
    echo "• 验证配置: python config.py"
    echo "• Docker 开发: docker-compose -f docker-compose.yml -f docker-compose.dev.yml up"
    echo "• Docker 生产: docker-compose up -d"
    echo ""
    
    log_info "文档位置:"
    echo "• README.md - 项目说明"
    echo "• .env.example - 配置模板"
    echo "• config.py - 配置管理代码"
}

# =================================
# 主函数
# =================================
main() {
    echo -e "${CYAN}项目初始化工具${NC}"
    echo "项目名称: $PROJECT_NAME"
    echo "项目类型: $PROJECT_TYPE"
    echo "目标目录: $CURRENT_DIR"
    echo ""
    
    # 验证输入
    validate_project_name
    validate_project_type
    validate_templates_dir
    
    # 检查现有文件
    check_existing_files
    
    # 执行初始化步骤
    create_env_files
    create_config_module
    create_switch_script
    create_docker_config
    create_project_files
    create_additional_files
    
    # 验证安装
    verify_installation
    
    # 显示完成信息
    show_completion_info
}

# =================================
# 脚本入口
# =================================
if [[ "${BASH_SOURCE[0]}" == "${0}" ]]; then
    main "$@"
fi