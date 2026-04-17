#!/bin/bash

# Django项目启动脚本

set -e  # 遇到错误立即退出

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# 打印带颜色的消息
print_info() {
    echo -e "${BLUE}[信息]${NC} $1"
}

print_success() {
    echo -e "${GREEN}[完成]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[警告]${NC} $1"
}

print_error() {
    echo -e "${RED}[错误]${NC} $1"
}

print_step() {
    echo -e "${BLUE}[步骤 $1]${NC} $2"
}

echo "========================================"
echo "   Django项目启动脚本"
echo "========================================"
echo ""

# 检查Python是否安装
if ! command -v python3 &> /dev/null && ! command -v python &> /dev/null; then
    print_error "未检测到Python，请先安装Python 3.8或更高版本"
    exit 1
fi

# 确定Python命令
if command -v python3 &> /dev/null; then
    PYTHON_CMD=python3
else
    PYTHON_CMD=python
fi

# 检查Python版本
PYTHON_VERSION=$($PYTHON_CMD --version 2>&1 | awk '{print $2}')
print_info "Python版本: $PYTHON_VERSION"
echo ""

# 检查虚拟环境
if [[ "$VIRTUAL_ENV" == "" ]]; then
    print_warning "未检测到虚拟环境，建议先激活虚拟环境"
    print_info "运行: source venv/bin/activate"
    echo ""
else
    print_info "虚拟环境: $VIRTUAL_ENV"
    echo ""
fi

# 检查环境变量文件
if [ ! -f .env ]; then
    print_warning "未找到 .env 文件"
    if [ -f .env.example ]; then
        print_info "从 .env.example 创建 .env 文件..."
        cp .env.example .env
        print_info "请编辑 .env 文件配置数据库连接信息"
    else
        print_info "请创建 .env 文件并配置数据库连接信息"
    fi
    exit 1
fi

# 检查requirements.txt
if [ ! -f requirements.txt ]; then
    print_error "未找到 requirements.txt 文件"
    exit 1
fi

# 安装依赖
print_step "1/5" "安装Python依赖..."
$PYTHON_CMD -m pip install -r requirements.txt
if [ $? -ne 0 ]; then
    print_error "依赖安装失败"
    exit 1
fi
print_success "依赖安装完成"
echo ""

# 数据库迁移
print_step "2/5" "执行数据库迁移..."
$PYTHON_CMD manage.py makemigrations || print_warning "makemigrations 执行失败，继续执行 migrate..."
$PYTHON_CMD manage.py migrate
if [ $? -ne 0 ]; then
    print_error "数据库迁移失败"
    exit 1
fi
print_success "数据库迁移完成"
echo ""

# 检查是否需要初始化数据
print_step "3/5" "检查是否需要初始化数据..."
if $PYTHON_CMD manage.py shell -c "from apps.users.models import User; exit(0 if User.objects.filter(email='admin@example.com').exists() else 1)" 2>/dev/null; then
    print_info "数据已存在，跳过初始化"
else
    print_info "检测到需要初始化数据"
    if [ -f scripts/init_data.py ]; then
        print_step "3.5/5" "初始化数据..."
        $PYTHON_CMD manage.py shell < scripts/init_data.py || print_warning "数据初始化失败，但将继续启动服务器"
        print_success "数据初始化完成"
    else
        print_warning "未找到 scripts/init_data.py，跳过数据初始化"
    fi
fi
echo ""

# 创建日志目录
print_step "4/5" "检查日志目录..."
if [ ! -d logs ]; then
    print_info "创建 logs 目录..."
    mkdir -p logs
fi
print_success "日志目录检查完成"
echo ""

# 收集静态文件（可选）
print_step "5/5" "检查静态文件..."
if [ "$DJANGO_ENV" = "production" ]; then
    print_info "生产环境，收集静态文件..."
    $PYTHON_CMD manage.py collectstatic --noinput
else
    $PYTHON_CMD manage.py collectstatic --noinput > /dev/null 2>&1 || true
fi
print_success "静态文件检查完成"
echo ""

# 启动服务器
echo "========================================"
echo "   启动Django开发服务器"
echo "========================================"
echo ""
print_info "API文档地址: http://127.0.0.1:8000/api/docs/"
print_info "管理后台地址: http://127.0.0.1:8000/admin/"
echo ""
print_info "默认账户:"
echo "  超级管理员: admin@example.com / 123456"
echo "  管理员: manager@example.com / 123456"
echo "  普通用户: user@example.com / 123456"
echo ""
print_info "按 Ctrl+C 停止服务器"
echo "========================================"
echo ""

$PYTHON_CMD manage.py runserver
