#!/bin/bash

# FastAPI 服务启动脚本（使用 Gunicorn 多 Worker 模式）

echo "========================================"
echo "启动日记 FastAPI 服务"
echo "========================================"

# 激活 conda 环境
source /root/anaconda3/etc/profile.d/conda.sh
conda activate diary

# 进入项目目录
cd /opt/diary/diary-backend/fastapi-service

# 安装依赖（如果需要）
echo "检查依赖..."
pip install -q -r requirements.txt

# 停止已有的 Gunicorn 进程
echo "停止已有服务..."
pkill -f "gunicorn.*diary_fastapi" 2>/dev/null || true

# 等待端口释放
sleep 2

# 启动 Gunicorn
echo "启动 Gunicorn..."
echo "Worker 数量: $(python -c "import multiprocessing; print(multiprocessing.cpu_count() * 2 + 1)")"

gunicorn main:app \
    -c gunicorn.conf.py \
    --daemon

# 检查启动状态
sleep 3
if pgrep -f "gunicorn.*diary_fastapi" > /dev/null; then
    echo "✅ FastAPI 服务启动成功！"
    echo "📍 地址: http://0.0.0.0:8000"
    echo "📊 Worker 数量: $(pgrep -c -f "gunicorn.*diary_fastapi")"
    echo ""
    echo "查看日志:"
    echo "  tail -f /tmp/gunicorn.log"
else
    echo "❌ 启动失败，请检查日志"
    exit 1
fi
