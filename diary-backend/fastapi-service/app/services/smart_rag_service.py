#!/usr/bin/env python3
"""
智能 RAG 服务
根据查询类型自动选择检索策略
"""

import re
from datetime import datetime, timedelta
from typing import List, Dict, Any, Optional
from enum import Enum

from app.services.embedding_service import embedding_service
from app.services.vector_store_service import vector_store_service
from app.services.qwen_service import qwen_service


class QueryType(Enum):
    """查询类型"""
    RECENT = "recent"           # 最近/最新相关
    TIME_RANGE = "time_range"   # 特定时间范围
    SEMANTIC = "semantic"       # 语义相似度
    SUMMARY = "summary"         # 总结/概括
    EMOTION = "emotion"         # 情绪相关


class SmartRAGService:
    """智能 RAG 服务"""

    # 时间关键词映射
    TIME_KEYWORDS = {
        "最近": {"days": 7, "description": "最近一周"},
        "最近一周": {"days": 7, "description": "最近一周"},
        "最近一个月": {"days": 30, "description": "最近一个月"},
        "最近一週": {"days": 7, "description": "最近一周"},
        "最近一個月": {"days": 30, "description": "最近一个月"},
        "昨天": {"days": 1, "description": "昨天"},
        "今天": {"days": 0, "description": "今天"},
        "上周": {"days": 14, "description": "上周", "offset": 7},
        "上週": {"days": 14, "description": "上周", "offset": 7},
        "上周的": {"days": 14, "description": "上周", "offset": 7},
        "这个月": {"days": 30, "description": "这个月"},
        "這個月": {"days": 30, "description": "这个月"},
        "近期": {"days": 14, "description": "近期"},
        " lately": {"days": 7, "description": "最近"},
        "最近怎么样": {"days": 7, "description": "最近"},
        "最近還好嗎": {"days": 7, "description": "最近"},
        "最近如何": {"days": 7, "description": "最近"},
        "最近過得如何": {"days": 7, "description": "最近"},
    }

    # 总结类关键词
    SUMMARY_KEYWORDS = [
        "总结", "總結", "概括", "总结一下", "总结一下", "总体", "整體",
        "这段时间", "這段時間", "整体情况", "整體情況",
    ]

    # 情绪类关键词
    EMOTION_KEYWORDS = [
        "心情", "情绪", "情緒", "感觉", "感覺", "开心", "難過", "焦虑", "焦慮",
        "压力", "壓力", "快乐", "快樂", "幸福", "沮丧", "沮喪", "失落",
    ]

    def __init__(self):
        self.embedding_service = embedding_service
        self.vector_store = vector_store_service
        self.qwen_service = qwen_service
        self.similarity_threshold = 0.3

    def analyze_query(self, query: str) -> tuple[QueryType, Dict[str, Any]]:
        """
        分析查询类型

        Returns:
            (查询类型, 额外参数)
        """
        query_lower = query.lower()

        # 1. 检查是否是时间相关查询
        for keyword, config in self.TIME_KEYWORDS.items():
            if keyword in query:
                return QueryType.RECENT, config

        # 2. 检查是否是总结类查询
        for keyword in self.SUMMARY_KEYWORDS:
            if keyword in query:
                return QueryType.SUMMARY, {}

        # 3. 检查是否是情绪类查询
        for keyword in self.EMOTION_KEYWORDS:
            if keyword in query:
                return QueryType.EMOTION, {}

        # 4. 检查是否包含具体时间
        time_pattern = r'(\d{4})[年/-](\d{1,2})[月/-](\d{1,2})[日号]?'
        match = re.search(time_pattern, query)
        if match:
            year, month, day = match.groups()
            return QueryType.TIME_RANGE, {
                "date": f"{year}-{month.zfill(2)}-{day.zfill(2)}"
            }

        # 5. 默认使用语义检索
        return QueryType.SEMANTIC, {}

    async def retrieve_diaries(
        self,
        user_id: str,
        query: str,
        query_type: QueryType,
        params: Dict[str, Any],
        top_k: int = 5
    ) -> List[Dict[str, Any]]:
        """
        根据查询类型检索日记
        """
        if query_type == QueryType.RECENT:
            # 检索最近日记
            days = params.get("days", 7)
            return await self._get_recent_diaries(user_id, days, top_k)

        elif query_type == QueryType.TIME_RANGE:
            # 检索特定日期
            date = params.get("date")
            return await self._get_diaries_by_date(user_id, date)

        elif query_type == QueryType.SUMMARY:
            # 总结需要更多日记
            return await self._get_recent_diaries(user_id, 30, top_k * 2)

        elif query_type == QueryType.EMOTION:
            # 情绪查询：先获取最近日记，再做情感分析
            recent = await self._get_recent_diaries(user_id, 30, top_k * 2)
            return await self._filter_by_emotion(recent, query)

        else:
            # 语义检索（原有逻辑）
            return await self._semantic_search(user_id, query, top_k)

    async def _get_recent_diaries(
        self,
        user_id: str,
        days: int,
        limit: int = 10
    ) -> List[Dict[str, Any]]:
        """获取最近的日记"""
        from sqlalchemy.ext.asyncio import create_async_engine
        from sqlalchemy import text

        DATABASE_URL = "postgresql+asyncpg://postgres:123456@localhost:5432/diary_db"
        engine = create_async_engine(DATABASE_URL, echo=False)

        async with engine.connect() as conn:
            # 计算日期范围
            end_date = datetime.now()
            start_date = end_date - timedelta(days=days)

            result = await conn.execute(text("""
                SELECT id as diary_id, content, create_time, mood, weather
                FROM diaries
                WHERE user_id = :user_id
                  AND deleted = 0
                  AND create_time >= :start_date
                ORDER BY create_time DESC
                LIMIT :limit
            """), {
                "user_id": user_id,
                "start_date": start_date,
                "limit": limit
            })

            rows = result.fetchall()
            await engine.dispose()

            # 转换为统一格式
            diaries = []
            for row in rows:
                diaries.append({
                    "diary_id": row.diary_id,
                    "content": row.content,
                    "create_time": row.create_time.isoformat() if row.create_time else None,
                    "mood": row.mood,
                    "weather": row.weather,
                    "similarity": 1.0,  # 时间检索默认高相似度
                    "retrieval_type": "time"
                })

            return diaries

    async def _get_diaries_by_date(
        self,
        user_id: str,
        date: str
    ) -> List[Dict[str, Any]]:
        """获取特定日期的日记"""
        from sqlalchemy.ext.asyncio import create_async_engine
        from sqlalchemy import text

        DATABASE_URL = "postgresql+asyncpg://postgres:123456@localhost:5432/diary_db"
        engine = create_async_engine(DATABASE_URL, echo=False)

        async with engine.connect() as conn:
            result = await conn.execute(text("""
                SELECT id as diary_id, content, create_time, mood, weather
                FROM diaries
                WHERE user_id = :user_id
                  AND deleted = 0
                  AND DATE(create_time) = :date
                ORDER BY create_time DESC
            """), {"user_id": user_id, "date": date})

            rows = result.fetchall()
            await engine.dispose()

            return [{
                "diary_id": row.diary_id,
                "content": row.content,
                "create_time": row.create_time.isoformat() if row.create_time else None,
                "mood": row.mood,
                "weather": row.weather,
                "similarity": 1.0,
                "retrieval_type": "date"
            } for row in rows]

    async def _semantic_search(
        self,
        user_id: str,
        query: str,
        top_k: int = 5
    ) -> List[Dict[str, Any]]:
        """语义相似度检索"""
        query_embedding = await self.embedding_service.get_embedding(query)

        results = await self.vector_store.search_similar_diaries(
            user_id, query_embedding, top_k,
            use_vector_type=True
        )

        # 添加检索类型标记
        for r in results:
            r["retrieval_type"] = "semantic"

        return [r for r in results if r["similarity"] >= self.similarity_threshold]

    async def _filter_by_emotion(
        self,
        diaries: List[Dict[str, Any]],
        query: str
    ) -> List[Dict[str, Any]]:
        """根据情绪关键词过滤日记"""
        # 这里可以添加更复杂的情感分析
        # 简单实现：返回最近的日记，让 LLM 分析
        return diaries[:5]

    async def chat_with_smart_rag(
        self,
        user_id: str,
        message: str,
        history: Optional[List[Dict[str, str]]] = None
    ) -> Dict[str, Any]:
        """
        智能 RAG 对话
        """
        # 1. 分析查询类型
        query_type, params = self.analyze_query(message)
        print(f"🧠 查询分析: 类型={query_type.value}, 参数={params}")

        # 2. 根据类型检索日记
        relevant_diaries = await self.retrieve_diaries(
            user_id, message, query_type, params
        )

        print(f"📚 检索到 {len(relevant_diaries)} 篇相关日记")
        for d in relevant_diaries[:3]:
            print(f"  - {d.get('retrieval_type', 'unknown')}: {d.get('content', '')[:50]}...")

        # 3. 构建增强的 prompt
        enhanced_prompt = await self._build_smart_prompt(
            message, query_type, params, relevant_diaries
        )

        # 4. 调用 AI 生成回复
        reply = await self.qwen_service.chat(enhanced_prompt, history)

        return {
            "reply": reply,
            "sources": relevant_diaries,
            "used_rag": len(relevant_diaries) > 0,
            "query_type": query_type.value,
            "retrieval_info": params
        }

    async def _build_smart_prompt(
        self,
        query: str,
        query_type: QueryType,
        params: Dict[str, Any],
        diaries: List[Dict[str, Any]]
    ) -> str:
        """构建智能 prompt"""

        if not diaries:
            return query

        # 构建上下文
        context_parts = []
        for i, diary in enumerate(diaries, 1):
            # 添加时间信息
            time_info = ""
            if diary.get('create_time'):
                time_info = f"[{diary['create_time'][:10]}] "

            # 添加心情和天气
            meta_info = ""
            if diary.get('mood') or diary.get('weather'):
                meta_parts = []
                if diary.get('mood'):
                    meta_parts.append(f"心情: {diary['mood']}")
                if diary.get('weather'):
                    meta_parts.append(f"天气: {diary['weather']}")
                meta_info = f"({', '.join(meta_parts)}) "

            context_parts.append(
                f"{i}. {time_info}{meta_info}\n{diary['content'][:300]}"
            )

        context = "\n\n".join(context_parts)

        # 根据查询类型定制 prompt
        if query_type == QueryType.RECENT:
            time_desc = params.get("description", "最近")
            prompt = f"""用户想了解{time_desc}的情况。以下是用户{time_desc}的日记记录：

{context}

请根据这些日记，总结用户{time_desc}的生活状态、心情变化和主要活动。回答要温暖亲切，像朋友聊天一样。

用户问：{query}"""

        elif query_type == QueryType.SUMMARY:
            prompt = f"""用户想要一个总结。以下是用户的日记记录：

{context}

请总结这段时间用户的生活状态、情绪变化和主要事件。给出整体印象和观察。

用户问：{query}"""

        elif query_type == QueryType.EMOTION:
            prompt = f"""用户询问情绪相关的问题。以下是用户的日记记录：

{context}

请分析用户的情绪状态，给出温暖的支持和建议。

用户问：{query}"""

        else:
            # 默认语义检索 prompt
            prompt = f"""基于用户的历史日记记录，回答以下问题。

用户的历史日记内容：
{context}

用户的问题：{query}

请根据上述日记内容回答用户的问题。如果日记中没有相关信息，请基于你的知识回答，但要说明这不是基于用户的日记记录。

回答要求：
1. 语气温暖、亲切，像知心朋友
2. 如果引用了日记内容，请自然地融入回答
3. 回复简洁，不超过200字
4. 适当使用emoji增加亲和力"""

        return prompt


# 全局实例
smart_rag_service = SmartRAGService()
