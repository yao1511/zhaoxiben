#!/bin/bash

# FastAPI 服务重启脚本

echo "========================================"
echo "重启日记 FastAPI 服务"
echo "========================================"

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

# 先停止
bash "$SCRIPT_DIR/stop.sh"

echo ""

# 再启动
bash "$SCRIPT_DIR/start.sh"
