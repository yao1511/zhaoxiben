# 朝夕本日记后端服务

混合架构：Spring Boot + FastAPI

## 项目结构

```
diary-backend/
├── springboot-service/     # Spring Boot 主服务 (端口: 8080)
│   ├── 用户认证
│   ├── 日记管理
│   ├── 文件上传
│   └── 统计数据
│
└── fastapi-service/        # FastAPI AI 服务 (端口: 8000)
    ├── AI 对话
    ├── 情感分析
    └── 聊天记录
```

## 技术栈

- **Spring Boot**: 用户管理、日记 CRUD、文件存储
- **FastAPI**: AI 对话、情感分析、聊天记录
- **PostgreSQL**: 数据存储
- **Redis**: 缓存
- **通义千问**: AI 能力

## 快速启动

### 1. 启动 PostgreSQL 和 Redis

```bash
# Docker 方式
docker run -d --name postgres -e POSTGRES_PASSWORD=postgres -p 5432:5432 postgres:15
docker run -d --name redis -p 6379:6379 redis:7
```

### 2. 初始化数据库

```bash
# 连接到 PostgreSQL 并执行 schema.sql
psql -U postgres -f springboot-service/src/main/resources/schema.sql
```

### 3. 启动 FastAPI 服务

```bash
cd fastapi-service

# 创建虚拟环境
python -m venv venv

# 激活虚拟环境
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# 安装依赖
pip install -r requirements.txt

# 配置环境变量
cp .env.example .env
# 编辑 .env 文件，配置 QWEN_API_KEY

# 启动服务
python main.py
```

服务将在 http://localhost:8000 启动

### 4. 启动 Spring Boot 服务

```bash
cd springboot-service

# 使用 Maven 启动
mvn spring-boot:run

# 或者打包后运行
mvn clean package
java -jar target/diary-springboot-1.0.0.jar
```

服务将在 http://localhost:8080 启动

## API 接口

### Spring Boot (http://localhost:8080)

| 方法 | 路径 | 说明 |
|------|------|------|
| POST | /api/auth/guest | 游客登录 |
| POST | /api/diary | 创建日记 |
| GET | /api/diary/list | 获取日记列表 |
| GET | /api/diary/{id} | 获取日记详情 |
| PUT | /api/diary/{id} | 更新日记 |
| DELETE | /api/diary/{id} | 删除日记 |
| GET | /api/diary/stats | 获取统计数据 |
| POST | /api/file/upload | 上传文件 |
| POST | /api/chat | AI 对话 |
| GET | /api/chat/history | 获取聊天历史 |

### FastAPI (http://localhost:8000)

| 方法 | 路径 | 说明 |
|------|------|------|
| POST | /v1/chat | AI 对话 |
| GET | /v1/chat/history/{user_id} | 获取聊天历史 |
| POST | /v1/analyze | 情感分析 |
| GET | /health | 健康检查 |

## 配置通义千问 API

1. 访问 https://dashscope.aliyun.com/
2. 注册并获取 API Key
3. 在 `fastapi-service/.env` 中配置：

```
QWEN_API_KEY=your-api-key-here
```

如果不配置，将使用模拟回复模式。

## 服务间调用流程

```
用户 → Spring Boot (8080) → FastAPI (8000) → 通义千问 API
          ↓                       ↓
       保存日记              保存聊天记录
          ↓                       ↓
      PostgreSQL            PostgreSQL
```

## 测试

### 1. 游客登录

```bash
curl -X POST http://localhost:8080/api/auth/guest
```

### 2. 创建日记

```bash
curl -X POST http://localhost:8080/api/diary \
  -H "Authorization: Bearer {token}" \
  -H "Content-Type: application/json" \
  -d '{"content": "今天天气真好", "weather": "晴天", "mood": "开心"}'
```

### 3. AI 对话

```bash
curl -X POST http://localhost:8080/api/chat \
  -H "Authorization: Bearer {token}" \
  -H "Content-Type: application/json" \
  -d '{"message": "帮我分析一下最近的情绪"}'
```

## 部署

### Docker Compose 部署

```bash
docker-compose up -d
```

### 手动部署

1. 分别打包两个服务
2. 部署到服务器
3. 配置 Nginx 反向代理
4. 配置域名和 HTTPS

## 注意事项

1. 生产环境请修改 JWT 密钥
2. 配置正确的数据库密码
3. 配置通义千问 API Key 以获得更好的 AI 体验
4. 建议配置日志收集和监控

## 后续优化

- [ ] 添加 RAG 功能（向量检索）
- [ ] 添加消息队列（RabbitMQ/Kafka）
- [ ] 添加缓存层（Redis）
- [ ] 添加限流和熔断
- [ ] 添加单元测试
