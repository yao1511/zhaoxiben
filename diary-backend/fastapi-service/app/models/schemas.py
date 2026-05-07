from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime


# 聊天请求
class ChatRequest(BaseModel):
    message: str
    user_id: str


# 聊天响应
class ChatResponse(BaseModel):
    reply: str
    message_id: Optional[str] = None


# 聊天记录项
class ChatMessage(BaseModel):
    id: int
    user_id: str
    role: str
    content: str
    create_time: datetime
    
    class Config:
        from_attributes = True


# 聊天历史响应
class ChatHistoryResponse(BaseModel):
    messages: List[ChatMessage]
    total: int


# 情感分析请求
class AnalyzeRequest(BaseModel):
    content: str


# 情感分析响应
class AnalyzeResponse(BaseModel):
    sentiment: str  # positive, negative, neutral
    score: float
    keywords: List[str]


# 通用响应
class ApiResponse(BaseModel):
    code: int = 0
    message: str = "success"
    data: Optional[dict] = None

    class Config:
        from_attributes = True
        arbitrary_types_allowed = True


# ========== RAG 相关模型 ==========

# 日记索引请求
class DiaryIndexRequest(BaseModel):
    diary_id: int
    user_id: str
    content: str


# RAG 对话响应
class RAGChatResponse(BaseModel):
    reply: str
    sources: List[dict]
    used_rag: bool


# 日记检索结果
class DiarySearchResult(BaseModel):
    diary_id: int
    content: str
    similarity: float
