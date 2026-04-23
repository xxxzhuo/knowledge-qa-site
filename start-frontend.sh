#!/bin/bash
# 启动前端服务

cd "$(dirname "$0")/frontend"

if [ ! -d "node_modules" ]; then
    echo "安装前端依赖..."
    npm install
fi

echo "启动前端开发服务器 (port 5173)..."
npm run dev
