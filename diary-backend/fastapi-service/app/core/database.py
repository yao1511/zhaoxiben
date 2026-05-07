from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy.orm import declarative_base
from sqlalchemy import Column, BigInteger, String, Text, DateTime, func, Identity, Float
from sqlalchemy.dialects.postgresql import ARRAY
from app.core.config import settings

# 创建异步引擎
engine = create_async_engine(
    settings.DATABASE_URL,
    echo=settings.DEBUG,
    future=True
)

# 创建会话工厂
AsyncSessionLocal = async_sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False
)

# 声明基类
Base = declarative_base()


# 聊天记录模型
class ChatHistory(Base):
    __tablename__ = "chat_history"

    id = Column(BigInteger, Identity(start=1, increment=1), primary_key=True, index=True)
    user_id = Column(String(64), nullable=False, index=True)
    role = Column(String(20), nullable=False)  # 'user' or 'assistant'
    content = Column(Text, nullable=False)
    create_time = Column(DateTime(timezone=True), server_default=func.now())


# 日记向量模型（用于 SQLAlchemy 管理，但实际使用 asyncpg 操作向量字段）
class DiaryEmbedding(Base):
    __tablename__ = "diary_embeddings"

    id = Column(BigInteger, Identity(start=1, increment=1), primary_key=True, index=True)
    diary_id = Column(BigInteger, nullable=False, unique=True, index=True)
    user_id = Column(String(64), nullable=False, index=True)
    content = Column(Text, nullable=False)
    # 向量字段使用普通数组存储，实际查询使用 raw SQL
    embedding_array = Column(ARRAY(Float), nullable=True)
    create_time = Column(DateTime(timezone=True), server_default=func.now())


# 依赖注入：获取数据库会话
async def get_db():
    async with AsyncSessionLocal() as session:
        try:
            yield session
        finally:
            await session.close()
