import traceback
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Optional

from app.core.database import get_db
from app.models.schemas import (
    ChatRequest,
    ChatResponse,
    ChatHistoryResponse,
    AnalyzeRequest,
    AnalyzeResponse,
    ApiResponse,
    DiaryIndexRequest,
    RAGChatResponse
)
from app.services.chat_service import chat_service
from app.services.qwen_service import qwen_service
from app.services.rag_service import rag_service
from app.services.smart_rag_service import smart_rag_service
from app.services.ai_rag_service import ai_rag_service

router = APIRouter()


@router.post("/chat", response_model=ApiResponse)
async def chat(
    request: ChatRequest,
    db: AsyncSession = Depends(get_db)
):
    """
    发送消息并获取 AI 回复
    """
    try:
        print(f"DEBUG: Received chat request - user_id: {request.user_id}, message: {request.message}")
        reply = await chat_service.chat(db, request.user_id, request.message)
        print(f"DEBUG: Chat reply: {reply[:50]}...")
        return ApiResponse(
            code=0,
            message="success",
            data={"reply": reply}
        )
    except Exception as e:
        error_detail = f"Error: {str(e)}\n{traceback.format_exc()}"
        print(error_detail)
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/chat/history/{user_id}", response_model=ApiResponse)
async def get_chat_history(
    user_id: str,
    page: int = 1,
    page_size: int = 20,
    db: AsyncSession = Depends(get_db)
):
    """
    获取用户聊天历史
    """
    try:
        result = await chat_service.get_chat_list(db, user_id, page, page_size)
        return ApiResponse(
            code=0,
            message="success",
            data=result
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.delete("/chat/history/{user_id}", response_model=ApiResponse)
async def clear_chat_history(
    user_id: str,
    db: AsyncSession = Depends(get_db)
):
    """
    清空用户聊天历史
    """
    try:
        success = await chat_service.clear_history(db, user_id)
        return ApiResponse(
            code=0,
            message="success",
            data={"cleared": success}
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/analyze", response_model=ApiResponse)
async def analyze_sentiment(request: AnalyzeRequest):
    """
    分析日记情感
    """
    try:
        result = await qwen_service.analyze_sentiment(request.content)
        return ApiResponse(
            code=0,
            message="success",
            data=result
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/health")
async def health_check():
    """
    健康检查接口
    """
    return {"status": "healthy", "service": "diary-ai-service"}


# ========== RAG 相关接口 ==========

@router.post("/rag/index", response_model=ApiResponse)
async def index_diary(request: DiaryIndexRequest):
    """
    索引日记内容到向量数据库
    """
    try:
        print(f"📥 收到索引请求: diary_id={request.diary_id}, user_id={request.user_id}")
        print(f"📝 内容长度: {len(request.content)} 字符")

        success = await rag_service.index_diary(
            diary_id=request.diary_id,
            user_id=request.user_id,
            content=request.content
        )

        if success:
            print(f"✅ 日记 {request.diary_id} 索引成功")
        else:
            print(f"❌ 日记 {request.diary_id} 索引失败")

        return ApiResponse(
            code=0 if success else 1,
            message="success" if success else "failed",
            data={"indexed": success}
        )
    except Exception as e:
        error_detail = f"Error: {str(e)}\n{traceback.format_exc()}"
        print(error_detail)
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/rag/chat", response_model=ApiResponse)
async def rag_chat(request: ChatRequest):
    """
    使用AI驱动的智能 RAG 进行对话
    """
    try:
        result = await ai_rag_service.chat_with_ai_rag(
            user_id=request.user_id,
            message=request.message
        )
        return ApiResponse(
            code=0,
            message="success",
            data=result
        )
    except Exception as e:
        error_detail = f"Error: {str(e)}\n{traceback.format_exc()}"
        print(error_detail)
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/rag/search/{user_id}", response_model=ApiResponse)
async def search_diaries(
    user_id: str,
    query: str,
    top_k: int = 5
):
    """
    搜索相关日记
    """
    try:
        results = await rag_service.search_relevant_diaries(
            user_id=user_id,
            query=query,
            top_k=top_k
        )
        return ApiResponse(
            code=0,
            message="success",
            data={"results": results}
        )
    except Exception as e:
        error_detail = f"Error: {str(e)}\n{traceback.format_exc()}"
        print(error_detail)
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/rag/analyze/{user_id}", response_model=ApiResponse)
async def analyze_with_rag(user_id: str):
    """
    基于 RAG 分析用户情绪
    """
    try:
        result = await rag_service.analyze_emotion_with_rag(user_id)
        return ApiResponse(
            code=0,
            message="success",
            data=result
        )
    except Exception as e:
        error_detail = f"Error: {str(e)}\n{traceback.format_exc()}"
        print(error_detail)
        raise HTTPException(status_code=500, detail=str(e))
