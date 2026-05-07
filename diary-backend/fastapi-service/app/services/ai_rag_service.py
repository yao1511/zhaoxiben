#!/usr/bin/env python3
"""
AI驱动的智能 RAG 服务
让AI自主判断查询策略并执行多轮查询
"""

import json
import re
from datetime import datetime, timedelta
from typing import List, Dict, Any, Optional
from enum import Enum

from app.services.embedding_service import embedding_service
from app.services.vector_store_service import vector_store_service
from app.services.qwen_service import qwen_service


class QueryStrategy(Enum):
    """查询策略类型"""
    RECENT = "recent"           # 查询最近日记
    TIME_RANGE = "time_range"   # 查询特定时间范围
    SEMANTIC = "semantic"       # 语义相似度搜索
    EMOTION = "emotion"         # 情绪分析查询
    SUMMARY = "summary"         # 总结概括
    COMPARE = "compare"         # 对比分析
    TREND = "trend"             # 趋势分析
    FACT = "fact"               # 事实查询（某人/某事/某地）


class AIRAGService:
    """AI驱动的RAG服务"""

    def __init__(self):
        self.embedding_service = embedding_service
        self.vector_store = vector_store_service
        self.qwen_service = qwen_service
        self.similarity_threshold = 0.3

    async def analyze_intent(self, query: str) -> Dict[str, Any]:
        """
        让AI分析用户查询意图，返回查询策略
        """
        prompt = f"""你是一个日记助手，需要分析用户的查询意图并选择合适的查询策略。

可选择的查询策略：
1. recent - 查询最近/最新的日记（如"最近怎么样"、"这周发生了什么"）
2. time_range - 查询特定时间范围（如"上周"、"上个月"、"2024年1月"）
3. semantic - 语义搜索（如"我喜欢吃什么"、"我的工作进展"）
4. emotion - 情绪相关（如"我最近心情如何"、"压力大吗"）
5. summary - 总结概括（如"总结一下"、"这段时间过得怎样"）
6. compare - 对比分析（如"和上个月比"、"这周和上周"）
7. trend - 趋势分析（如"情绪变化"、"生活状态趋势"）
8. fact - 事实查询（如"我那天去了哪里"、"我提到了谁"）

用户查询："{query}"

请分析并返回JSON格式：
{{
    "strategy": "策略名称",
    "reason": "选择该策略的原因",
    "params": {{
        "days": 7,
        "description": "最近一周"
    }},
    "query_rewrite": "优化后的查询语句"
}}

注意：
- strategy必须是上述8种之一
- params根据策略填写，recent/time_range需要days，semantic/fact需要query_rewrite
- 如果涉及时间，请在params中标注days或date_range"""

        try:
            response = await self.qwen_service.chat(prompt)
            # 提取JSON
            json_match = re.search(r'\{.*\}', response, re.DOTALL)
            if json_match:
                result = json.loads(json_match.group())
                print(f"🧠 AI意图分析: {result}")
                return result
        except Exception as e:
            print(f"❌ 意图分析失败: {e}")

        # 默认返回语义搜索
        return {
            "strategy": "semantic",
            "reason": "默认策略",
            "params": {},
            "query_rewrite": query
        }

    async def execute_query(
        self,
        user_id: str,
        strategy: str,
        params: Dict[str, Any],
        query_rewrite: str
    ) -> List[Dict[str, Any]]:
        """
        根据策略执行查询
        """
        print(f"🔍 执行查询: strategy={strategy}, params={params}")

        if strategy == "recent":
            days = params.get("days", 7)
            return await self._get_recent_diaries(user_id, days)

        elif strategy == "time_range":
            if "date" in params:
                return await self._get_diaries_by_date(user_id, params["date"])
            elif "days" in params:
                return await self._get_recent_diaries(user_id, params["days"])
            else:
                # 尝试解析时间范围
                return await self._get_recent_diaries(user_id, 30)

        elif strategy == "semantic":
            return await self._semantic_search(user_id, query_rewrite)

        elif strategy == "emotion":
            # 情绪查询：获取最近日记 + 语义搜索情绪相关
            recent = await self._get_recent_diaries(user_id, 30)
            emotion_related = await self._semantic_search(
                user_id, f"心情 情绪 感受 {query_rewrite}", top_k=10
            )
            # 合并去重
            all_diaries = recent + emotion_related
            seen = set()
            unique = []
            for d in all_diaries:
                if d["diary_id"] not in seen:
                    seen.add(d["diary_id"])
                    unique.append(d)
            return unique[:10]

        elif strategy == "summary":
            # 总结需要更多日记
            return await self._get_recent_diaries(user_id, 30, limit=20)

        elif strategy == "compare":
            # 对比需要两个时间段
            recent = await self._get_recent_diaries(user_id, 7)
            previous = await self._get_recent_diaries(user_id, 14, limit=10)
            # 标记时间段
            for d in recent:
                d["period"] = "recent"
            for d in previous:
                d["period"] = "previous"
            return recent + previous

        elif strategy == "trend":
            # 趋势分析需要更多数据点
            return await self._get_recent_diaries(user_id, 30, limit=20)

        elif strategy == "fact":
            # 事实查询：语义搜索 + 时间范围搜索
            semantic_results = await self._semantic_search(user_id, query_rewrite, top_k=10)
            # 同时搜索相关时间
            recent = await self._get_recent_diaries(user_id, 30, limit=5)
            all_diaries = semantic_results + recent
            seen = set()
            unique = []
            for d in all_diaries:
                if d["diary_id"] not in seen:
                    seen.add(d["diary_id"])
                    unique.append(d)
            return unique[:10]

        else:
            return await self._semantic_search(user_id, query_rewrite)

    async def generate_answer(
        self,
        query: str,
        strategy: str,
        diaries: List[Dict[str, Any]],
        history: Optional[List[Dict[str, str]]] = None
    ) -> str:
        """
        让AI根据查询结果生成答案
        """
        if not diaries:
            # 没有日记记录时，作为普通对话回答
            prompt = f"""用户问了一个问题，但我没有找到用户的日记记录。

用户的问题："{query}"

请作为用户的知心朋友，自然地回答这个问题。可以基于你的知识回答，但要说明这不是基于用户的日记记录。回答要温暖亲切，像朋友聊天一样，不超过200字。"""
            reply = await self.qwen_service.chat(prompt, history)
            return reply

        # 构建日记上下文
        context_parts = []
        for i, diary in enumerate(diaries[:8], 1):  # 最多8篇
            time_info = ""
            if diary.get('create_time'):
                time_info = f"[{diary['create_time'][:10]}] "

            meta_info = ""
            if diary.get('mood') or diary.get('weather'):
                meta_parts = []
                if diary.get('mood'):
                    meta_parts.append(f"心情: {diary['mood']}")
                if diary.get('weather'):
                    meta_parts.append(f"天气: {diary['weather']}")
                meta_info = f"({', '.join(meta_parts)}) "

            period_info = ""
            if diary.get('period'):
                period_info = f"[{diary['period']}] "

            context_parts.append(
                f"{i}. {period_info}{time_info}{meta_info}\n{diary['content'][:250]}"
            )

        context = "\n\n".join(context_parts)

        # 根据策略构建不同的prompt
        prompts = {
            "recent": f"""用户想了解最近的情况。以下是用户最近的日记记录：

{context}

请根据这些日记，总结用户最近的生活状态、心情变化和主要活动。回答要温暖亲切，像朋友聊天一样，不超过200字。""",

            "time_range": f"""用户询问特定时间的情况。以下是该时间段的日记记录：

{context}

请总结这段时间用户的生活状态和主要事件。回答要具体、温暖，不超过200字。""",

            "semantic": f"""用户问了一个问题。以下是相关的日记记录：

{context}

请根据日记内容回答用户的问题："{query}"

如果日记中有相关信息，请自然地融入回答。如果没有直接相关信息，请基于日记的整体内容给出合理的回应，或者作为朋友正常回答。回答不超过200字。""",

            "emotion": f"""用户询问情绪相关的问题。以下是最近的日记记录：

{context}

请分析用户的情绪状态，给出温暖的支持和建议。可以引用日记中的具体内容。回答不超过200字。""",

            "summary": f"""用户想要一个总结。以下是用户的日记记录：

{context}

请总结这段时间用户的生活状态、情绪变化和主要事件。给出整体印象和观察，不超过200字。""",

            "compare": f"""用户想要对比分析。以下是不同时间段的日记记录：

{context}

请对比分析[recent]最近和[previous]之前的变化，包括生活状态、情绪等方面的差异。不超过200字。""",

            "trend": f"""用户想了解趋势变化。以下是用户近期的日记记录：

{context}

请分析用户这段时间的趋势变化，包括情绪、生活状态等方面。给出观察和建议，不超过200字。""",

            "fact": f"""用户询问一个具体的事实。以下是相关的日记记录：

{context}

请根据日记内容回答用户的问题："{query}"

请尽量准确地回答。如果日记中没有直接记录，请基于已有信息给出合理的回应，或者作为朋友正常交流。不超过200字。"""
        }

        prompt = prompts.get(strategy, prompts["semantic"])

        # 调用AI生成答案
        reply = await self.qwen_service.chat(prompt, history)
        return reply

    async def chat_with_ai_rag(
        self,
        user_id: str,
        message: str,
        history: Optional[List[Dict[str, str]]] = None
    ) -> Dict[str, Any]:
        """
        AI驱动的RAG对话流程
        """
        print(f"\n{'='*50}")
        print(f"📝 用户查询: {message}")
        print(f"{'='*50}")

        # 第1步：AI分析查询意图
        print("\n🔍 步骤1: AI分析查询意图...")
        intent = await self.analyze_intent(message)
        strategy = intent.get("strategy", "semantic")
        params = intent.get("params", {})
        query_rewrite = intent.get("query_rewrite", message)
        reason = intent.get("reason", "")

        print(f"✅ 策略: {strategy}")
        print(f"📝 原因: {reason}")
        print(f"🔄 重写查询: {query_rewrite}")

        # 第2步：执行查询
        print(f"\n🔍 步骤2: 执行{strategy}查询...")
        diaries = await self.execute_query(user_id, strategy, params, query_rewrite)
        print(f"📚 检索到 {len(diaries)} 篇相关日记")

        # 第3步：AI生成答案
        print("\n🤖 步骤3: AI生成答案...")
        reply = await self.generate_answer(message, strategy, diaries, history)

        print(f"\n✅ 完成!")
        print(f"{'='*50}\n")

        return {
            "reply": reply,
            "sources": diaries,
            "used_rag": len(diaries) > 0,
            "strategy": strategy,
            "reason": reason,
            "query_rewrite": query_rewrite
        }

    # ========== 底层查询方法 ==========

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

            return [{
                "diary_id": row.diary_id,
                "content": row.content,
                "create_time": row.create_time.isoformat() if row.create_time else None,
                "mood": row.mood,
                "weather": row.weather,
                "similarity": 1.0,
                "retrieval_type": "time"
            } for row in rows]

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

        for r in results:
            r["retrieval_type"] = "semantic"

        return [r for r in results if r["similarity"] >= self.similarity_threshold]


# 全局实例
ai_rag_service = AIRAGService()
