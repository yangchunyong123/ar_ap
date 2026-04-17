@echo off
chcp 65001 >nul
setlocal enabledelayedexpansion

echo ========================================
echo    Django项目启动脚本
echo ========================================
echo.

REM 检查Python是否安装
python --version >nul 2>&1
if errorlevel 1 (
    echo [错误] 未检测到Python，请先安装Python 3.8或更高版本
    pause
    exit /b 1
)

REM 检查Python版本
for /f "tokens=2" %%i in ('python --version 2^>^&1') do set PYTHON_VERSION=%%i
echo [信息] Python版本: %PYTHON_VERSION%

REM 检查虚拟环境
if "%VIRTUAL_ENV%"=="" (
    echo [警告] 未检测到虚拟环境，建议先激活虚拟环境
    echo [提示] 运行: venv\Scripts\activate
    echo.
) else (
    echo [信息] 虚拟环境: %VIRTUAL_ENV%
    echo.
)

REM 检查环境变量文件
if not exist .env (
    echo [警告] 未找到 .env 文件
    if exist .env.example (
        echo [信息] 从 .env.example 创建 .env 文件...
        copy .env.example .env >nul
        echo [提示] 请编辑 .env 文件配置数据库连接信息
    ) else (
        echo [提示] 请创建 .env 文件并配置数据库连接信息
    )
    echo.
    pause
    exit /b 1
)

REM 检查requirements.txt
if not exist requirements.txt (
    echo [错误] 未找到 requirements.txt 文件
    pause
    exit /b 1
)

REM 安装依赖
echo [步骤 1/5] 安装Python依赖...
pip install -r requirements.txt
if errorlevel 1 (
    echo [错误] 依赖安装失败
    pause
    exit /b 1
)
echo [完成] 依赖安装完成
echo.

REM 数据库迁移
echo [步骤 2/5] 执行数据库迁移...
python manage.py makemigrations
if errorlevel 1 (
    echo [警告] makemigrations 执行失败，继续执行 migrate...
)
python manage.py migrate
if errorlevel 1 (
    echo [错误] 数据库迁移失败
    pause
    exit /b 1
)
echo [完成] 数据库迁移完成
echo.

REM 检查是否需要初始化数据
echo [步骤 3/5] 检查是否需要初始化数据...
python manage.py shell -c "from apps.users.models import User; exit(0 if User.objects.filter(email='admin@example.com').exists() else 1)" >nul 2>&1
if errorlevel 1 (
    echo [信息] 检测到需要初始化数据
    if exist scripts\init_data.py (
        echo [步骤 3.5/5] 初始化数据...
        python manage.py shell < scripts\init_data.py
        if errorlevel 1 (
            echo [警告] 数据初始化失败，但将继续启动服务器
        ) else (
            echo [完成] 数据初始化完成
        )
    ) else (
        echo [警告] 未找到 scripts\init_data.py，跳过数据初始化
    )
) else (
    echo [信息] 数据已存在，跳过初始化
)
echo.

REM 创建日志目录
echo [步骤 4/5] 检查日志目录...
if not exist logs (
    echo [信息] 创建 logs 目录...
    mkdir logs
)
echo [完成] 日志目录检查完成
echo.

REM 收集静态文件（可选）
echo [步骤 5/5] 检查静态文件...
python manage.py collectstatic --noinput >nul 2>&1
echo [完成] 静态文件检查完成
echo.

REM 启动服务器
echo ========================================
echo    启动Django开发服务器
echo ========================================
echo.
echo [信息] API文档地址: http://127.0.0.1:8000/api/docs/
echo [信息] 管理后台地址: http://127.0.0.1:8000/admin/
echo.
echo [提示] 默认账户:
echo       超级管理员: admin@example.com / 123456
echo       管理员: manager@example.com / 123456
echo       普通用户: user@example.com / 123456
echo.
echo [提示] 按 Ctrl+C 停止服务器
echo ========================================
echo.

python manage.py runserver

pause
