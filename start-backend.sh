#!/bin/bash
# 启动后端服务

cd "$(dirname "$0")/backend"

# 检查虚拟环境
if [ ! -d "venv" ]; then
    echo "创建 Python 虚拟环境..."
    python3.11 -m venv venv
fi

source venv/bin/activate
echo "安装 Python 依赖..."
pip install -r requirements.txt -q

echo "启动后端服务 (port 8000)..."
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
