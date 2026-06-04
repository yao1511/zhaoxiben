from typing import List, Dict, Any, Optional
from app.services.embedding_service import embedding_service
from app.services.vector_store_service import vector_store_service
from app.services.qwen_service import qwen_service


class RAGService:
    """RAG (检索增强生成) 服务"""
    
    def __init__(self):
        self.embedding_service = embedding_service
        self.vector_store = vector_store_service
        self.qwen_service = qwen_service
        self.similarity_threshold = 0.3  # 相似度阈值（降低以获取更多结果）
        
    async def initialize(self):
        """初始化 RAG 服务"""
        try:
            # 尝试初始化 pgvector 扩展
            vector_available = await self.vector_store.init_vector_extension()

            # 创建表（根据 pgvector 是否可用选择类型）
            await self.vector_store.create_diary_embeddings_table(use_vector_type=vector_available)

            if vector_available:
                print("[OK] RAG Service initialized with pgvector")
            else:
                print("[WARN] RAG Service initialized without pgvector (using fallback)")

            self.vector_available = vector_available
        except Exception as e:
            print(f"[ERROR] RAG Service initialization failed: {e}")
            self.vector_available = False
    
    async def index_diary(
        self, 
        diary_id: int, 
        user_id: str, 
        content: str
    ) -> bool:
        """
        索引日记内容
        
        Args:
            diary_id: 日记ID
            user_id: 用户ID
            content: 日记内容
            
        Returns:
            是否成功
        """
        try:
            print(f"🔄 开始索引日记 {diary_id}")
            
            # 获取 embedding
            embedding = await self.embedding_service.get_embedding(content)
            print(f"✅ 获取 embedding 成功，维度: {len(embedding)}")
            
            # 检查 vector_available
            vector_available = getattr(self, 'vector_available', True)
            print(f"📊 vector_available: {vector_available}")
            
            # 存储到向量数据库
            success = await self.vector_store.store_diary_embedding(
                diary_id, user_id, content, embedding,
                use_vector_type=vector_available
            )
            
            print(f"{'✅' if success else '❌'} 存储结果: {success}")
            return success
        except Exception as e:
            print(f"❌ Error indexing diary: {e}")
            import traceback
            traceback.print_exc()
            return False
            return False
    
    async def search_relevant_diaries(
        self, 
        user_id: str, 
        query: str, 
        top_k: int = 5
    ) -> List[Dict[str, Any]]:
        """
        搜索相关日记
        
        Args:
            user_id: 用户ID
            query: 查询文本
            top_k: 返回数量
            
        Returns:
            相关日记列表
        """
        try:
            # 获取查询的 embedding
            query_embedding = await self.embedding_service.get_embedding(query)
            
            # 搜索相似日记
            results = await self.vector_store.search_similar_diaries(
                user_id, query_embedding, top_k,
                use_vector_type=getattr(self, 'vector_available', True)
            )

            print(f"🔍 检索到 {len(results)} 条相关日记")
            for r in results:
                print(f"  - 日记ID: {r.get('diary_id')}, 相似度: {r.get('similarity', 0):.4f}")

            # 过滤低相似度的结果
            filtered_results = [
                r for r in results
                if r["similarity"] >= self.similarity_threshold
            ]

            print(f"✅ 过滤后剩余 {len(filtered_results)} 条 (阈值: {self.similarity_threshold})")

            return filtered_results
        except Exception as e:
            print(f"Error searching relevant diaries: {e}")
            return []
    
    async def chat_with_rag(
        self, 
        user_id: str, 
        message: str, 
        history: Optional[List[Dict[str, str]]] = None
    ) -> Dict[str, Any]:
        """
        使用 RAG 进行对话
        
        Args:
            user_id: 用户ID
            message: 用户消息
            history: 历史对话
            
        Returns:
            包含回复和检索结果的字典
        """
        try:
            # 1. 检索相关日记
            relevant_diaries = await self.search_relevant_diaries(
                user_id, message, top_k=3
            )
            
            # 2. 构建增强的 prompt
            enhanced_prompt = await self._build_rag_prompt(
                message, relevant_diaries
            )
            
            # 3. 调用 AI 生成回复
            reply = await self.qwen_service.chat(enhanced_prompt, history)
            
            return {
                "reply": reply,
                "sources": relevant_diaries,
                "used_rag": len(relevant_diaries) > 0
            }
        except Exception as e:
            print(f"Error in RAG chat: {e}")
            # 出错时回退到普通对话
            reply = await self.qwen_service.chat(message, history)
            return {
                "reply": reply,
                "sources": [],
                "used_rag": False
            }
    
    async def _build_rag_prompt(
        self, 
        query: str, 
        relevant_diaries: List[Dict[str, Any]]
    ) -> str:
        """
        构建 RAG prompt
        
        Args:
            query: 用户查询
            relevant_diaries: 相关日记
            
        Returns:
            增强后的 prompt
        """
        if not relevant_diaries:
            return query
        
        # 构建上下文
        context_parts = []
        for i, diary in enumerate(relevant_diaries, 1):
            context_parts.append(
                f"[{i}] {diary['content']}\n"
                f"(相关度: {diary['similarity']:.2f})"
            )
        
        context = "\n\n".join(context_parts)
        
        # 构建增强 prompt
        enhanced_prompt = f"""基于用户的历史日记记录，回答以下问题。

用户的历史日记内容：
{context}

用户的问题：{query}

请根据上述日记内容回答用户的问题。如果日记中没有相关信息，请基于你的知识回答，但要说明这不是基于用户的日记记录。

回答要求：
1. 语气温暖、亲切，像知心朋友
2. 如果引用了日记内容，请自然地融入回答
3. 回复简洁，不超过200字
4. 适当使用emoji增加亲和力"""
        
        return enhanced_prompt
    
    async def analyze_emotion_with_rag(
        self, 
        user_id: str
    ) -> Dict[str, Any]:
        """
        基于 RAG 分析用户情绪趋势
        
        Args:
            user_id: 用户ID
            
        Returns:
            情绪分析结果
        """
        try:
            # 获取用户的日记数量
            diary_count = await self.vector_store.get_user_diary_count(user_id)
            
            if diary_count == 0:
                return {
                    "has_data": False,
                    "message": "您还没有写日记记录，开始记录第一篇日记吧！"
                }
            
            # 搜索近期情绪相关的日记
            emotion_queries = [
                "开心 快乐 高兴 愉快",
                "难过 伤心 沮丧 失落",
                "焦虑 紧张 压力 担心",
                "平静 放松 舒适 安心"
            ]
            
            emotion_scores = {}
            for query in emotion_queries:
                results = await self.search_relevant_diaries(
                    user_id, query, top_k=5
                )
                if results:
                    avg_similarity = sum(r["similarity"] for r in results) / len(results)
                    emotion_scores[query.split()[0]] = avg_similarity
            
            # 构建分析 prompt
            analysis_prompt = f"""基于用户的 {diary_count} 篇日记，分析用户的情绪状态。

情绪关键词匹配度：
{emotion_scores}

请给出：
1. 整体情绪状态评估
2. 情绪变化趋势
3. 个性化的建议（基于日记内容）

回复格式：
- 整体情绪：[描述]
- 趋势分析：[分析]
- 建议：[具体建议]"""
            
            reply = await self.qwen_service.chat(analysis_prompt)
            
            return {
                "has_data": True,
                "diary_count": diary_count,
                "analysis": reply,
                "emotion_scores": emotion_scores
            }
        except Exception as e:
            print(f"Error analyzing emotion with RAG: {e}")
            return {
                "has_data": False,
                "message": "分析过程中出现错误，请稍后再试"
            }


# 全局实例
rag_service = RAGService()
