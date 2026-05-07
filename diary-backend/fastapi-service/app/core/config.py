from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    # 应用配置
    APP_NAME: str = "Diary AI Service"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = True
    
    # 服务器配置
    HOST: str = "0.0.0.0"
    PORT: int = 8000
    
    # 数据库配置
    DATABASE_URL: str = "postgresql+asyncpg://postgres:123456@localhost:5432/diary_db"
    
    # 通义千问 API 配置
    QWEN_API_KEY: str = "sk-4631dd287581450998178c5cbacb514c"
    QWEN_MODEL: str = "qwen-plus"
    QWEN_API_URL: str = "https://dashscope.aliyuncs.com/api/v1/services/aigc/text-generation/generation"
    
    # JWT 配置（与 Spring Boot 保持一致）
    JWT_SECRET: str = "your-secret-key-here-change-in-production"
    JWT_ALGORITHM: str = "HS256"
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


settings = Settings()
