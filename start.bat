@echo off
echo ========================================
echo   Document Assistant 启动脚本
echo ========================================
echo.

echo [1/3] 检查虚拟环境...
if not exist ".venv\Scripts\activate.bat" (
    echo 错误：未找到虚拟环境 .venv
    echo 请先创建虚拟环境并安装依赖
    pause
    exit /b 1
)

echo [2/3] 激活虚拟环境...
call .venv\Scripts\activate.bat

echo [3/3] 安装依赖（如需要）...
pip install -r requirements.txt >nul 2>&1

echo.
echo ========================================
echo   启动 Document Assistant
echo ========================================
echo.
echo 启动后请访问: http://localhost:8000
echo 按 Ctrl+C 停止服务器
echo.

python api.py

pause