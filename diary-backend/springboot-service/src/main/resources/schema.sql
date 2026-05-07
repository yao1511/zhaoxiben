-- 注意：先手动创建数据库
-- CREATE DATABASE diary_db;
-- 然后连接到数据库执行以下 SQL

-- 用户表
CREATE TABLE IF NOT EXISTS users (
    id BIGINT PRIMARY KEY,
    user_id VARCHAR(64) UNIQUE NOT NULL,
    nickname VARCHAR(100),
    avatar VARCHAR(500),
    phone VARCHAR(20),
    email VARCHAR(100),
    gender INT DEFAULT 0,
    birthday VARCHAR(20),
    signature VARCHAR(500),
    login_type VARCHAR(20) DEFAULT 'guest',
    username VARCHAR(50) UNIQUE,
    password VARCHAR(255),
    create_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    update_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    deleted INT DEFAULT 0
);

-- 用户名唯一索引
CREATE UNIQUE INDEX IF NOT EXISTS idx_users_username ON users(username) WHERE username IS NOT NULL;

-- 日记表
CREATE TABLE IF NOT EXISTS diaries (
    id BIGINT PRIMARY KEY,
    user_id VARCHAR(64) NOT NULL,
    content TEXT NOT NULL,
    weather VARCHAR(20),
    mood VARCHAR(20),
    images TEXT,
    voice_url VARCHAR(500),
    tags TEXT,
    word_count INT DEFAULT 0,
    is_public BOOLEAN DEFAULT FALSE,
    share_code VARCHAR(20),
    create_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    update_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    delete_time TIMESTAMP,
    deleted INT DEFAULT 0
);

-- 用户统计表
CREATE TABLE IF NOT EXISTS user_stats (
    user_id VARCHAR(64) PRIMARY KEY,
    streak_days INT DEFAULT 0,
    total_diaries INT DEFAULT 0,
    total_words INT DEFAULT 0,
    last_diary_date VARCHAR(20),
    create_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    update_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 聊天记录表
CREATE TABLE IF NOT EXISTS chat_history (
    id BIGINT PRIMARY KEY,
    user_id VARCHAR(64) NOT NULL,
    role VARCHAR(20) NOT NULL,
    content TEXT NOT NULL,
    create_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 创建索引
CREATE INDEX IF NOT EXISTS idx_diaries_user_id ON diaries(user_id);
CREATE INDEX IF NOT EXISTS idx_diaries_create_time ON diaries(create_time);
CREATE INDEX IF NOT EXISTS idx_chat_history_user_id ON chat_history(user_id);
