# 朝夕本日记应用 - Code Wiki

## 项目概述

**朝夕本**是一款智能日记应用，采用混合架构设计，结合Spring Boot和FastAPI两大后端技术栈，提供日记记录、AI对话、情感分析、RAG检索等智能功能。

### 核心特性
- 📝 日记CRUD管理（支持图片、语音、标签）
- 🤖 AI智能对话（基于通义千问）
- 🔍 RAG向量检索（基于日记内容的智能问答）
- 😊 情感分析与情绪追踪
- 📊 用户统计与连续打卡
- 🔐 JWT身份认证（支持游客/微信/账号密码登录）

---

## 系统架构

### 整体架构图

```
┌─────────────────────────────────────────────────────────────────┐
│                         前端层 (UniApp)                          │
│                    微信小程序 / H5 / App                          │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│                      API 网关 / 负载均衡                          │
└─────────────────────────────────────────────────────────────────┘
                              │
            ┌─────────────────┴─────────────────┐
            ▼                                   ▼
┌──────────────────────────┐      ┌──────────────────────────┐
│   Spring Boot 主服务      │      │   FastAPI AI 服务        │
│   (端口: 8080)           │◄────►│   (端口: 8000)           │
│                          │      │                          │
│ • 用户认证与管理          │      │ • AI 对话服务            │
│ • 日记CRUD               │      │ • 情感分析               │
│ • 文件上传               │      │ • RAG 向量检索           │
│ • 统计数据               │      │ • 聊天记录管理           │
└──────────────────────────┘      └──────────────────────────┘
            │                                   │
            └─────────────────┬─────────────────┘
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│                      数据层                                      │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐          │
│  │  PostgreSQL  │  │    Redis     │  │  pgvector    │          │
│  │  (主数据库)   │  │   (缓存)     │  │ (向量扩展)   │          │
│  └──────────────┘  └──────────────┘  └──────────────┘          │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│                   外部服务                                       │
│              通义千问 API (阿里云 DashScope)                      │
└─────────────────────────────────────────────────────────────────┘
```

### 服务间调用关系

```
用户请求 → Spring Boot (8080)
    ├── 认证/日记/文件 → 直接处理 → PostgreSQL
    ├── AI对话 → 转发 → FastAPI (8000) → 通义千问 API
    ├── RAG检索 → 转发 → FastAPI (8000) → pgvector
    └── 情感分析 → 转发 → FastAPI (8000) → 通义千问 API
```

---

## 项目结构

```
diary-backend/
├── springboot-service/          # Spring Boot 主服务
│   ├── src/main/java/com/diary/
│   │   ├── client/             # HTTP客户端（调用FastAPI）
│   │   ├── config/             # 配置类
│   │   ├── controller/         # REST API控制器
│   │   ├── dto/                # 数据传输对象
│   │   ├── entity/             # 实体类
│   │   ├── interceptor/        # 拦截器（JWT认证）
│   │   ├── mapper/             # MyBatis-Plus Mapper
│   │   ├── service/            # 业务逻辑层
│   │   └── utils/              # 工具类
│   ├── src/main/resources/
│   │   ├── application.yml     # 应用配置
│   │   └── schema.sql          # 数据库初始化脚本
│   ├── Dockerfile
│   └── pom.xml                 # Maven依赖
│
├── fastapi-service/            # FastAPI AI服务
│   ├── app/
│   │   ├── api/
│   │   │   └── routes.py       # API路由定义
│   │   ├── core/
│   │   │   ├── config.py       # 配置管理
│   │   │   └── database.py     # 数据库连接
│   │   ├── models/
│   │   │   └── schemas.py      # Pydantic模型
│   │   └── services/
│   │       ├── ai_rag_service.py      # AI驱动的RAG服务
│   │       ├── chat_service.py        # 聊天服务
│   │       ├── embedding_service.py   # 文本嵌入服务
│   │       ├── qwen_service.py        # 通义千问服务
│   │       ├── rag_service.py         # RAG核心服务
│   │       ├── smart_rag_service.py   # 智能RAG服务
│   │       └── vector_store_service.py # 向量存储服务
│   ├── main.py                 # 应用入口
│   ├── requirements.txt        # Python依赖
│   ├── Dockerfile
│   └── .env.example            # 环境变量模板
│
├── docker-compose.yml          # Docker编排配置
└── README.md                   # 项目说明

朝夕本/                         # UniApp前端项目
├── components/                 # 组件
│   └── tab-bar/               # 底部导航栏
├── pages/                     # 页面
│   ├── index/                 # 首页
│   ├── login/                 # 登录页
│   ├── write-diary/           # 写日记
│   ├── diary-detail/          # 日记详情
│   ├── diary-history/         # 日记历史
│   ├── ai-assistant/          # AI助手
│   ├── mood-weekly/           # 情绪周报
│   ├── profile/               # 个人中心
│   └── edit-profile/          # 编辑资料
├── uniCloud-aliyun/           # 云函数
│   ├── cloudfunctions/        # 云函数
│   │   ├── ai/               # AI相关
│   │   ├── diary/            # 日记相关
│   │   ├── morning_evening/  # 早晚安功能
│   │   ├── sync/             # 数据同步
│   │   └── user/             # 用户相关
│   └── database/              # 数据库schema
├── utils/
│   └── api.js                 # API封装
├── App.vue                    # 应用入口
├── main.js                    # 主入口
├── manifest.json              # 应用配置
└── pages.json                 # 页面路由
```

---

## 核心模块详解

### 1. Spring Boot 主服务 (springboot-service)

#### 1.1 技术栈
- **框架**: Spring Boot 3.2.0
- **JDK**: Java 17
- **数据库**: PostgreSQL + MyBatis-Plus 3.5.7
- **缓存**: Redis
- **认证**: JWT (auth0-java-jwt 4.4.0)
- **HTTP客户端**: WebFlux WebClient
- **构建工具**: Maven

#### 1.2 核心类说明

##### 入口类
| 类名 | 路径 | 职责 |
|------|------|------|
| [DiaryApplication](file:///d:/python/日记/diary-backend/springboot-service/src/main/java/com/diary/DiaryApplication.java) | `com.diary` | Spring Boot应用入口，启用Mapper扫描和异步支持 |

##### 实体类 (Entity)
| 类名 | 路径 | 说明 |
|------|------|------|
| [User](file:///d:/python/日记/diary-backend/springboot-service/src/main/java/com/diary/entity/User.java) | `com.diary.entity` | 用户实体，包含userId、昵称、头像、登录方式等 |
| [Diary](file:///d:/python/日记/diary-backend/springboot-service/src/main/java/com/diary/entity/Diary.java) | `com.diary.entity` | 日记实体，包含内容、天气、心情、图片、标签等 |
| [UserStats](file:///d:/python/日记/diary-backend/springboot-service/src/main/java/com/diary/entity/UserStats.java) | `com.diary.entity` | 用户统计实体，包含连续打卡天数、总日记数、总字数等 |
| [ChatHistory](file:///d:/python/日记/diary-backend/springboot-service/src/main/java/com/diary/entity/ChatHistory.java) | `com.diary.entity` | 聊天记录实体 |

##### 控制器 (Controller)
| 类名 | 路径 | 职责 |
|------|------|------|
| [AuthController](file:///d:/python/日记/diary-backend/springboot-service/src/main/java/com/diary/controller/AuthController.java) | `com.diary.controller` | 认证接口：游客登录、微信登录、账号密码登录、注册 |
| [DiaryController](file:///d:/python/日记/diary-backend/springboot-service/src/main/java/com/diary/controller/DiaryController.java) | `com.diary.controller` | 日记接口：CRUD、搜索、按日期查询 |
| [ChatController](file:///d:/python/日记/diary-backend/springboot-service/src/main/java/com/diary/controller/ChatController.java) | `com.diary.controller` | 聊天接口：AI对话、聊天历史、情感分析、RAG相关 |
| [FileController](file:///d:/python/日记/diary-backend/springboot-service/src/main/java/com/diary/controller/FileController.java) | `com.diary.controller` | 文件接口：上传图片/语音 |
| [UserController](file:///d:/python/日记/diary-backend/springboot-service/src/main/java/com/diary/controller/UserController.java) | `com.diary.controller` | 用户接口：获取/更新用户信息、统计 |
| [MoodController](file:///d:/python/日记/diary-backend/springboot-service/src/main/java/com/diary/controller/MoodController.java) | `com.diary.controller` | 情绪接口：情绪分析、周报 |

##### 服务层 (Service)
| 类名 | 路径 | 关键方法 | 说明 |
|------|------|----------|------|
| [UserService](file:///d:/python/日记/diary-backend/springboot-service/src/main/java/com/diary/service/UserService.java) | `com.diary.service` | `guestLogin()`, `wechatLogin()`, `passwordLogin()`, `register()`, `getUserStats()` | 用户业务逻辑，支持多种登录方式 |
| [DiaryService](file:///d:/python/日记/diary-backend/springboot-service/src/main/java/com/diary/service/DiaryService.java) | `com.diary.service` | `createDiary()`, `getDiaryById()`, `updateDiary()`, `deleteDiary()`, `searchDiaries()`, `calculateStreakDays()` | 日记业务逻辑，包含RAG索引、连续打卡计算 |
| [MoodService](file:///d:/python/日记/diary-backend/springboot-service/src/main/java/com/diary/service/MoodService.java) | `com.diary.service` | - | 情绪分析业务逻辑 |

##### 客户端 (Client)
| 类名 | 路径 | 职责 |
|------|------|------|
| [AiServiceClient](file:///d:/python/日记/diary-backend/springboot-service/src/main/java/com/diary/client/AiServiceClient.java) | `com.diary.client` | 调用FastAPI的AI服务：对话、情感分析、聊天历史 |
| [RagServiceClient](file:///d:/python/日记/diary-backend/springboot-service/src/main/java/com/diary/client/RagServiceClient.java) | `com.diary.client` | 调用FastAPI的RAG服务：索引日记、RAG对话、搜索、情绪分析 |

##### 拦截器与工具
| 类名 | 路径 | 职责 |
|------|------|------|
| [JwtInterceptor](file:///d:/python/日记/diary-backend/springboot-service/src/main/java/com/diary/interceptor/JwtInterceptor.java) | `com.diary.interceptor` | JWT认证拦截器，验证Token有效性 |
| [JwtUtil](file:///d:/python/日记/diary-backend/springboot-service/src/main/java/com/diary/utils/JwtUtil.java) | `com.diary.utils` | JWT工具类：生成Token、验证Token、提取用户信息 |
| [PasswordUtil](file:///d:/python/日记/diary-backend/springboot-service/src/main/java/com/diary/utils/PasswordUtil.java) | `com.diary.utils` | 密码加密工具（BCrypt） |

#### 1.3 API 接口列表

**认证接口** (`/api/auth`)
| 方法 | 路径 | 说明 |
|------|------|------|
| POST | `/guest` | 游客登录 |
| POST | `/wechat` | 微信登录 |
| POST | `/login` | 账号密码登录 |
| POST | `/register` | 用户注册 |

**日记接口** (`/api/diary`)
| 方法 | 路径 | 说明 |
|------|------|------|
| POST | `/` | 创建日记 |
| GET | `/` | 获取日记列表（分页） |
| GET | `/{id}` | 获取日记详情 |
| PUT | `/{id}` | 更新日记 |
| DELETE | `/{id}` | 删除日记 |
| GET | `/search` | 搜索日记 |
| GET | `/by-date` | 按日期获取日记 |

**聊天接口** (`/api/chat`)
| 方法 | 路径 | 说明 |
|------|------|------|
| POST | `/` | AI对话 |
| GET | `/history` | 获取聊天历史 |
| DELETE | `/history` | 清空聊天历史 |
| POST | `/analyze` | 情感分析 |
| POST | `/rag` | RAG对话 |
| GET | `/rag/search` | 搜索相关日记 |
| GET | `/rag/analyze` | 基于RAG的情绪分析 |

---

### 2. FastAPI AI 服务 (fastapi-service)

#### 2.1 技术栈
- **框架**: FastAPI 0.104.1
- **Python**: 3.9+
- **数据库**: SQLAlchemy 2.0 + asyncpg (异步PostgreSQL)
- **向量数据库**: pgvector
- **AI模型**: 通义千问 (阿里云 DashScope)
- **嵌入模型**: 本地embedding服务
- **服务器**: Uvicorn

#### 2.2 核心模块说明

##### 入口与配置
| 文件 | 路径 | 说明 |
|------|------|------|
| [main.py](file:///d:/python/日记/diary-backend/fastapi-service/main.py) | 根目录 | FastAPI应用入口，生命周期管理，CORS配置 |
| [config.py](file:///d:/python/日记/diary-backend/fastapi-service/app/core/config.py) | `app.core` | 配置管理：应用配置、数据库URL、通义千问API配置、JWT配置 |
| [database.py](file:///d:/python/日记/diary-backend/fastapi-service/app/core/database.py) | `app.core` | 异步数据库连接、会话管理、ChatHistory模型 |

##### API路由
| 文件 | 路径 | 说明 |
|------|------|------|
| [routes.py](file:///d:/python/日记/diary-backend/fastapi-service/app/api/routes.py) | `app.api` | 所有API端点定义：聊天、分析、RAG相关接口 |

##### 服务层
| 文件 | 路径 | 核心功能 | 关键方法 |
|------|------|----------|----------|
| [qwen_service.py](file:///d:/python/日记/diary-backend/fastapi-service/app/services/qwen_service.py) | `app.services` | 通义千问API调用 | `chat()`, `analyze_sentiment()`, `_mock_reply()` |
| [chat_service.py](file:///d:/python/日记/diary-backend/fastapi-service/app/services/chat_service.py) | `app.services` | 聊天业务逻辑 | `get_chat_history()`, `save_message()`, `chat()`, `get_chat_list()`, `clear_history()` |
| [rag_service.py](file:///d:/python/日记/diary-backend/fastapi-service/app/services/rag_service.py) | `app.services` | RAG核心服务 | `initialize()`, `index_diary()`, `search_relevant_diaries()`, `chat_with_rag()`, `analyze_emotion_with_rag()` |
| [embedding_service.py](file:///d:/python/日记/diary-backend/fastapi-service/app/services/embedding_service.py) | `app.services` | 文本向量化 | `get_embedding()` |
| [vector_store_service.py](file:///d:/python/日记/diary-backend/fastapi-service/app/services/vector_store_service.py) | `app.services` | 向量存储操作 | `init_vector_extension()`, `store_diary_embedding()`, `search_similar_diaries()` |
| [ai_rag_service.py](file:///d:/python/日记/diary-backend/fastapi-service/app/services/ai_rag_service.py) | `app.services` | AI驱动的智能RAG | `chat_with_ai_rag()` |
| [smart_rag_service.py](file:///d:/python/日记/diary-backend/fastapi-service/app/services/smart_rag_service.py) | `app.services` | 智能RAG服务 | - |

#### 2.3 API 接口列表

**聊天接口**
| 方法 | 路径 | 说明 |
|------|------|------|
| POST | `/v1/chat` | 发送消息获取AI回复 |
| GET | `/v1/chat/history/{user_id}` | 获取聊天历史 |
| DELETE | `/v1/chat/history/{user_id}` | 清空聊天历史 |

**分析接口**
| 方法 | 路径 | 说明 |
|------|------|------|
| POST | `/v1/analyze` | 分析日记情感 |

**RAG接口**
| 方法 | 路径 | 说明 |
|------|------|------|
| POST | `/v1/rag/index` | 索引日记到向量数据库 |
| POST | `/v1/rag/chat` | 使用RAG进行对话 |
| GET | `/v1/rag/search/{user_id}` | 搜索相关日记 |
| GET | `/v1/rag/analyze/{user_id}` | 基于RAG分析情绪 |

**系统接口**
| 方法 | 路径 | 说明 |
|------|------|------|
| GET | `/health` | 健康检查 |
| GET | `/` | 服务信息 |
| GET | `/docs` | Swagger文档 |

---

### 3. 前端 (UniApp)

#### 3.1 技术栈
- **框架**: UniApp (Vue 3)
- **平台**: 微信小程序、H5、App
- **云开发**: uniCloud (阿里云)
- **UI**: 原生组件 + 自定义组件

#### 3.2 页面结构
| 页面 | 路径 | 功能 |
|------|------|------|
| 首页 | `pages/index/index.vue` | 展示日记列表、快捷入口 |
| 登录页 | `pages/login/login.vue` | 游客/微信/账号密码登录 |
| 写日记 | `pages/write-diary/write-diary.vue` | 创建/编辑日记 |
| 日记详情 | `pages/diary-detail/diary-detail.vue` | 查看日记详情 |
| 日记历史 | `pages/diary-history/diary-history.vue` | 历史日记列表 |
| AI助手 | `pages/ai-assistant/ai-assistant.vue` | AI对话界面 |
| 情绪周报 | `pages/mood-weekly/mood-weekly.vue` | 情绪统计图表 |
| 个人中心 | `pages/profile/profile.vue` | 用户信息、统计 |
| 编辑资料 | `pages/edit-profile/edit-profile.vue` | 修改个人信息 |

#### 3.3 云函数
| 云函数 | 路径 | 功能 |
|--------|------|------|
| ai | `uniCloud-aliyun/cloudfunctions/ai/` | AI相关接口封装 |
| diary | `uniCloud-aliyun/cloudfunctions/diary/` | 日记CRUD接口 |
| morning_evening | `uniCloud-aliyun/cloudfunctions/morning_evening/` | 早晚安功能 |
| sync | `uniCloud-aliyun/cloudfunctions/sync/` | 数据同步 |
| user | `uniCloud-aliyun/cloudfunctions/user/` | 用户相关接口 |

---

## 数据库设计

### 表结构

#### users (用户表)
```sql
CREATE TABLE users (
    id BIGINT PRIMARY KEY,              -- 自增ID
    user_id VARCHAR(64) UNIQUE,         -- 用户唯一标识
    nickname VARCHAR(100),              -- 昵称
    avatar VARCHAR(500),                -- 头像URL
    phone VARCHAR(20),                  -- 手机号
    email VARCHAR(100),                 -- 邮箱
    gender INT DEFAULT 0,               -- 性别
    birthday VARCHAR(20),               -- 生日
    signature VARCHAR(500),             -- 个性签名
    login_type VARCHAR(20),             -- 登录类型: guest/wechat/password
    username VARCHAR(50),               -- 用户名（账号密码登录）
    password VARCHAR(255),              -- 密码（加密存储）
    create_time TIMESTAMP,              -- 创建时间
    update_time TIMESTAMP,              -- 更新时间
    deleted INT DEFAULT 0               -- 逻辑删除标记
);
```

#### diaries (日记表)
```sql
CREATE TABLE diaries (
    id BIGINT PRIMARY KEY,              -- 自增ID
    user_id VARCHAR(64),                -- 用户ID
    content TEXT,                       -- 日记内容
    weather VARCHAR(20),                -- 天气
    mood VARCHAR(20),                   -- 心情
    images TEXT,                        -- 图片列表（JSON）
    voice_url VARCHAR(500),             -- 语音URL
    tags TEXT,                          -- 标签列表（JSON）
    word_count INT DEFAULT 0,           -- 字数统计
    is_public BOOLEAN DEFAULT FALSE,    -- 是否公开
    share_code VARCHAR(20),             -- 分享码
    create_time TIMESTAMP,              -- 创建时间
    update_time TIMESTAMP,              -- 更新时间
    delete_time TIMESTAMP,              -- 删除时间
    deleted INT DEFAULT 0               -- 逻辑删除标记
);
```

#### user_stats (用户统计表)
```sql
CREATE TABLE user_stats (
    user_id VARCHAR(64) PRIMARY KEY,    -- 用户ID
    streak_days INT DEFAULT 0,          -- 连续打卡天数
    total_diaries INT DEFAULT 0,        -- 总日记数
    total_words INT DEFAULT 0,          -- 总字数
    last_diary_date VARCHAR(20),        -- 最后写日记日期
    create_time TIMESTAMP,              -- 创建时间
    update_time TIMESTAMP               -- 更新时间
);
```

#### chat_history (聊天记录表)
```sql
CREATE TABLE chat_history (
    id BIGINT PRIMARY KEY,              -- 自增ID
    user_id VARCHAR(64),                -- 用户ID
    role VARCHAR(20),                   -- 角色: user/assistant
    content TEXT,                       -- 消息内容
    create_time TIMESTAMP               -- 创建时间
);
```

#### diary_embeddings (日记向量表)
```sql
-- 由pgvector扩展支持
CREATE TABLE diary_embeddings (
    id SERIAL PRIMARY KEY,
    diary_id BIGINT,                    -- 日记ID
    user_id VARCHAR(64),                -- 用户ID
    content TEXT,                       -- 日记内容
    embedding vector(1536),             -- 向量表示（维度根据模型而定）
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

---

## 核心流程

### 1. 用户认证流程

```
┌─────────┐     ┌─────────────────┐     ┌─────────────┐     ┌──────────┐
│  用户   │────►│  AuthController │────►│ UserService │────►│ UserMapper│
└─────────┘     └─────────────────┘     └─────────────┘     └──────────┘
                      │
                      ▼
                ┌──────────┐
                │ JwtUtil  │──► 生成JWT Token
                └──────────┘
```

**支持的登录方式：**
1. **游客登录**: 自动生成userId，创建临时用户
2. **微信登录**: 通过code获取openid（当前为模拟实现）
3. **账号密码登录**: 验证用户名密码，返回Token
4. **注册**: 创建新用户，密码BCrypt加密

### 2. 创建日记流程

```
用户提交日记
    │
    ▼
DiaryController.createDiary()
    │
    ▼
DiaryService.createDiary()
    ├── 保存日记到数据库
    ├── 更新用户统计（updateUserStats）
    └── 索引到RAG（ragServiceClient.indexDiary()）
            │
            ▼
    FastAPI /v1/rag/index
            │
            ▼
    RAGService.index_diary()
            ├── 获取文本embedding
            └── 存储到向量数据库
```

### 3. AI对话流程

```
用户发送消息
    │
    ▼
ChatController.chat()
    │
    ▼
AiServiceClient.chat()
    │
    ▼
FastAPI /v1/chat
    │
    ▼
ChatService.chat()
    ├── 保存用户消息到数据库
    ├── 获取历史记录（最近10条）
    ├── 调用QwenService.chat()
    │       └── 调用通义千问API
    └── 保存AI回复到数据库
```

### 4. RAG对话流程

```
用户发送消息
    │
    ▼
ChatController.ragChat()
    │
    ▼
RagServiceClient.chatWithRag()
    │
    ▼
FastAPI /v1/rag/chat
    │
    ▼
AIRagService.chat_with_ai_rag()
    │
    ├── 1. 检索相关日记
    │   └── RAGService.search_relevant_diaries()
    │       ├── 获取查询embedding
    │       └── 向量数据库相似度搜索
    │
    ├── 2. 构建增强Prompt（包含相关日记上下文）
    │
    └── 3. 调用AI生成回复
        └── QwenService.chat()
```

---

## 依赖关系

### Maven依赖 (Spring Boot)

```xml
<!-- Spring Boot Starters -->
spring-boot-starter-web          # Web MVC
spring-boot-starter-validation   # 参数校验
spring-boot-starter-data-redis   # Redis支持

<!-- 数据库 -->
mybatis-plus-spring-boot3-starter  # MyBatis-Plus
postgresql                         # PostgreSQL驱动

<!-- 认证与安全 -->
java-jwt                           # JWT实现
spring-security-crypto             # 密码加密

<!-- 工具 -->
lombok                             # 代码简化
fastjson                           # JSON处理
spring-boot-starter-webflux        # WebClient
```

### Python依赖 (FastAPI)

```
fastapi==0.104.1           # Web框架
uvicorn[standard]==0.24.0  # ASGI服务器
sqlalchemy==2.0.23         # ORM
asyncpg==0.29.0            # 异步PostgreSQL
pgvector==0.2.4            # 向量数据库扩展
httpx==0.25.2              # HTTP客户端
pydantic==2.5.0            # 数据验证
pydantic-settings==2.1.0   # 配置管理
numpy==1.26.2              # 数值计算
scikit-learn==1.3.2        # 机器学习工具
```

---

## 运行方式

### 本地开发环境

#### 1. 启动基础设施
```bash
# Docker方式启动PostgreSQL和Redis
docker run -d --name postgres -e POSTGRES_PASSWORD=postgres -p 5432:5432 postgres:15
docker run -d --name redis -p 6379:6379 redis:7
```

#### 2. 初始化数据库
```bash
# 执行schema.sql创建表结构
psql -U postgres -f diary-backend/springboot-service/src/main/resources/schema.sql
```

#### 3. 启动FastAPI服务
```bash
cd diary-backend/fastapi-service

# 创建虚拟环境
python -m venv venv

# 激活虚拟环境（Windows）
venv\Scripts\activate

# 安装依赖
pip install -r requirements.txt

# 配置环境变量
cp .env.example .env
# 编辑.env配置QWEN_API_KEY

# 启动服务
python main.py
# 服务地址: http://localhost:8000
```

#### 4. 启动Spring Boot服务
```bash
cd diary-backend/springboot-service

# Maven启动
mvn spring-boot:run

# 或打包后运行
mvn clean package
java -jar target/diary-springboot-1.0.0.jar

# 服务地址: http://localhost:8080
```

### Docker Compose部署

```bash
cd diary-backend

# 启动所有服务
docker-compose up -d

# 服务地址:
# - Spring Boot: http://localhost:8080
# - FastAPI: http://localhost:8000
# - PostgreSQL: localhost:5432
# - Redis: localhost:6379
```

### 前端运行

```bash
cd 朝夕本

# H5模式
npm run dev:h5

# 微信小程序模式
npm run dev:mp-weixin
```

---

## 配置说明

### Spring Boot配置 (application.yml)

```yaml
server:
  port: 8080

spring:
  datasource:
    url: jdbc:postgresql://localhost:5432/diary_db
    username: postgres
    password: postgres
  redis:
    host: localhost
    port: 6379

jwt:
  secret: your-secret-key
  expiration: 86400000  # 24小时

ai:
  service:
    url: http://localhost:8000  # FastAPI服务地址
```

### FastAPI配置 (.env)

```bash
# 应用配置
APP_NAME=Diary AI Service
APP_VERSION=1.0.0
DEBUG=True
HOST=0.0.0.0
PORT=8000

# 数据库
DATABASE_URL=postgresql+asyncpg://postgres:postgres@localhost:5432/diary_db

# 通义千问API
QWEN_API_KEY=your-api-key
QWEN_MODEL=qwen-plus
QWEN_API_URL=https://dashscope.aliyuncs.com/api/v1/services/aigc/text-generation/generation

# JWT配置
JWT_SECRET=your-secret-key
JWT_ALGORITHM=HS256
```

---

## 关键设计决策

### 1. 混合架构设计
- **Spring Boot**: 处理业务逻辑、用户认证、数据持久化，利用Java生态的成熟度和企业级特性
- **FastAPI**: 处理AI相关功能，利用Python在AI/ML领域的优势，异步高性能

### 2. RAG实现方案
- **向量数据库**: 使用PostgreSQL的pgvector扩展，避免引入额外的向量数据库组件
- **嵌入服务**: 使用本地embedding模型，降低对外部服务的依赖
- **相似度阈值**: 0.3（可配置），平衡召回率和精确度

### 3. 数据一致性
- 日记创建时同步索引到RAG，采用异步调用+失败降级策略
- 使用Spring事务保证数据库操作原子性

### 4. 安全设计
- JWT Token认证，支持Token过期刷新
- 密码BCrypt加密存储
- 接口权限控制（JWTInterceptor）
- 用户数据隔离（所有查询带userId过滤）

---

## 扩展与优化方向

### 已规划功能
- [x] RAG向量检索
- [ ] 消息队列（RabbitMQ/Kafka）
- [ ] 分布式缓存（Redis集群）
- [ ] 限流和熔断
- [ ] 单元测试覆盖

### 潜在优化点
1. **性能**: 日记列表添加Redis缓存
2. **可观测性**: 接入Prometheus + Grafana监控
3. **日志**: 统一日志收集（ELK）
4. **部署**: Kubernetes编排，支持水平扩容
5. **AI**: 支持多模型切换、模型微调

---

## 常见问题

### Q: 如何配置通义千问API？
A: 访问 https://dashscope.aliyun.com/ 注册获取API Key，配置到`fastapi-service/.env`的`QWEN_API_KEY`。

### Q: pgvector如何安装？
A: 参考`INSTALL_PGVECTOR_WINDOWS.md`，或使用Docker部署已包含pgvector的PostgreSQL镜像。

### Q: 服务间调用失败如何处理？
A: 检查`application.yml`中的`ai.service.url`配置，确保Spring Boot能访问FastAPI服务。

### Q: 如何查看API文档？
A: FastAPI自动生成Swagger文档，访问 http://localhost:8000/docs

---

*文档版本: 1.0*  
*最后更新: 2026-05-07*  
*维护者: 朝夕本开发团队*
