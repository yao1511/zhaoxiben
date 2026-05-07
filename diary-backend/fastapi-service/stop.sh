#!/bin/bash

# FastAPI 服务停止脚本

echo "停止 FastAPI 服务..."

# 停止 Gunicorn 进程
pkill -f "gunicorn.*diary_fastapi" 2>/dev/null

# 等待进程结束
sleep 2

# 检查是否还有残留进程
if pgrep -f "gunicorn.*diary_fastapi" > /dev/null; then
    echo "强制停止..."
    pkill -9 -f "gunicorn.*diary_fastapi" 2>/dev/null
fi

echo "✅ 服务已停止"
