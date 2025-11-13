#!/bin/bash

echo "正在启动开发者平台后端服务..."
echo ""

# 检查Python是否安装
if ! command -v python3 &> /dev/null; then
    echo "错误: 未找到Python，请先安装Python 3.8+"
    exit 1
fi

echo "Python版本:"
python3 --version
echo ""

# 检查依赖是否安装
echo "检查依赖包..."
if ! python3 -c "import fastapi" 2>/dev/null; then
    echo "依赖包未安装，正在安装..."
    pip3 install -r requirements.txt
    if [ $? -ne 0 ]; then
        echo "错误: 依赖安装失败"
        exit 1
    fi
fi

echo ""
echo "启动服务..."
echo "API文档地址: http://localhost:8000/api/docs"
echo "ReDoc文档地址: http://localhost:8000/api/redoc"
echo ""

python3 run.py

