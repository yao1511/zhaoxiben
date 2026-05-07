"""
Gunicorn 配置文件 - 优化并发性能
"""
import multiprocessing
import os

# 绑定地址
bind = f"0.0.0.0:{os.getenv('PORT', '8000')}"

# Worker 数量 = CPU 核心数 * 2 + 1
# 对于轻量服务器(通常2核)，设置为 4-5 个 worker
workers = int(os.getenv('WORKERS', multiprocessing.cpu_count() * 2 + 1))

# 每个 worker 的线程数
threads = int(os.getenv('THREADS', '4'))

# Worker 类型 - 使用 uvicorn 的 worker 类
worker_class = "uvicorn.workers.UvicornWorker"

# 连接等待队列的最大长度
backlog = 2048

# 超时时间（秒）
timeout = 120

# 保持连接时间（秒）
keepalive = 5

# 最大请求数（达到后 worker 会重启，防止内存泄漏）
max_requests = 10000
max_requests_jitter = 1000

# 日志配置
accesslog = "-"  # 输出到 stdout
errorlog = "-"   # 输出到 stderr
loglevel = os.getenv('LOG_LEVEL', 'info')

# 进程名称
proc_name = "diary_fastapi"

# 是否后台运行
daemon = False

# PID 文件
pidfile = "/tmp/gunicorn.pid"

# 预加载应用（节省内存）
preload_app = True

# 工作模式
worker_connections = 1000
