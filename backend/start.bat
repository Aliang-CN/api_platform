@echo off
echo 正在启动开发者平台后端服务...
echo.

REM 检查Python是否安装
python --version >nul 2>&1
if errorlevel 1 (
    echo 错误: 未找到Python，请先安装Python 3.8+
    pause
    exit /b 1
)

echo Python版本:
python --version
echo.

REM 检查依赖是否安装
echo 检查依赖包...
python -c "import fastapi" >nul 2>&1
if errorlevel 1 (
    echo 依赖包未安装，正在安装...
    pip install -r requirements.txt
    if errorlevel 1 (
        echo 错误: 依赖安装失败
        pause
        exit /b 1
    )
)

echo.
echo 启动服务...
echo API文档地址: http://localhost:8000/api/docs
echo ReDoc文档地址: http://localhost:8000/api/redoc
echo.

python run.py

pause

