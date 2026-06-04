from typing import List, Dict, Any, Optional
import asyncpg
import numpy as np
from app.core.config import settings


class VectorStoreService:
    """向量存储服务，用于存储和检索日记向量"""
    
    def __init__(self):
        # 将 SQLAlchemy 格式转换为 asyncpg 格式
        # postgresql+asyncpg:// -> postgresql://
        self.database_url = settings.DATABASE_URL.replace("postgresql+asyncpg://", "postgresql://")
        
    async def _get_connection(self):
        """获取数据库连接"""
        return await asyncpg.connect(self.database_url)
    
    async def init_vector_extension(self) -> bool:
        """
        初始化 pgvector 扩展

        Returns:
            是否成功
        """
        conn = await self._get_connection()
        try:
            await conn.execute("CREATE EXTENSION IF NOT EXISTS vector")
            print("[OK] Vector extension initialized")
            return True
        except Exception as e:
            print(f"[WARN] Vector extension not available: {e}")
            print("[INFO] Please install pgvector in PostgreSQL first:")
            print("   1. Windows: https://github.com/pgvector/pgvector#windows")
            print("   2. 或执行: CREATE EXTENSION vector;")
            return False
        finally:
            await conn.close()
    
    async def create_diary_embeddings_table(self, use_vector_type: bool = True):
        """
        创建日记向量表

        Args:
            use_vector_type: 是否使用 vector 类型（pgvector 安装后）
        """
        conn = await self._get_connection()
        try:
            # 检查表是否存在
            table_exists = await conn.fetchval("""
                SELECT EXISTS (
                    SELECT FROM information_schema.tables 
                    WHERE table_name = 'diary_embeddings'
                )
            """)

            if table_exists:
                # 检查 embedding 字段是否存在
                column_info = await conn.fetchrow("""
                    SELECT data_type, udt_name 
                    FROM information_schema.columns 
                    WHERE table_name = 'diary_embeddings' AND column_name = 'embedding'
                """)

                if column_info:
                    current_type = column_info['udt_name']
                    expected_type = 'vector' if use_vector_type else '_float4'

                    if current_type != expected_type:
                        print(f"⚠️  表结构不匹配，删除旧表重建 (当前: {current_type}, 期望: {expected_type})")
                        await conn.execute("DROP TABLE IF EXISTS diary_embeddings CASCADE")
                        table_exists = False
                else:
                    print(f"⚠️  embedding 字段不存在，删除旧表重建")
                    await conn.execute("DROP TABLE IF EXISTS diary_embeddings CASCADE")
                    table_exists = False

            if not table_exists:
                if use_vector_type:
                    # 使用 pgvector 的 vector 类型
                    await conn.execute("""
                        CREATE TABLE diary_embeddings (
                            id SERIAL PRIMARY KEY,
                            diary_id BIGINT NOT NULL,
                            user_id VARCHAR(64) NOT NULL,
                            content TEXT NOT NULL,
                            embedding vector(1536),
                            create_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                            UNIQUE(diary_id)
                        )
                    """)

                    # 创建向量索引
                    await conn.execute("""
                        CREATE INDEX idx_diary_embeddings_vector
                        ON diary_embeddings USING ivfflat (embedding vector_cosine_ops)
                    """)
                else:
                    # 降级方案：使用普通数组存储向量
                    await conn.execute("""
                        CREATE TABLE diary_embeddings (
                            id SERIAL PRIMARY KEY,
                            diary_id BIGINT NOT NULL,
                            user_id VARCHAR(64) NOT NULL,
                            content TEXT NOT NULL,
                            embedding FLOAT[],
                            create_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                            UNIQUE(diary_id)
                        )
                    """)

                # 创建用户ID索引
                await conn.execute("""
                    CREATE INDEX idx_diary_embeddings_user_id
                    ON diary_embeddings(user_id)
                """)

                print("✅ Diary embeddings table created")
            else:
                print("✅ Diary embeddings table already exists with correct schema")

        except Exception as e:
            print(f"⚠️  Error creating table: {e}")
            raise
        finally:
            await conn.close()
    
    async def store_diary_embedding(
        self,
        diary_id: int,
        user_id: str,
        content: str,
        embedding: List[float],
        use_vector_type: bool = True
    ) -> bool:
        """
        存储日记向量

        Args:
            diary_id: 日记ID
            user_id: 用户ID
            content: 日记内容
            embedding: 向量
            use_vector_type: 是否使用 vector 类型

        Returns:
            是否成功
        """
        conn = await self._get_connection()
        try:
            print(f"💾 存储日记 {diary_id}, use_vector_type={use_vector_type}")

            if use_vector_type:
                # 使用 pgvector 的 vector 类型
                embedding_str = f"[{','.join(map(str, embedding))}]"
                print(f"📝 embedding_str 长度: {len(embedding_str)}")

                await conn.execute("""
                    INSERT INTO diary_embeddings (diary_id, user_id, content, embedding)
                    VALUES ($1, $2, $3, $4::vector)
                    ON CONFLICT (diary_id)
                    DO UPDATE SET
                        content = EXCLUDED.content,
                        embedding = EXCLUDED.embedding,
                        create_time = CURRENT_TIMESTAMP
                """, diary_id, user_id, content, embedding_str)
                print(f"✅ 使用 vector 类型存储成功")
            else:
                # 降级方案：使用普通数组
                print(f"📝 使用普通数组存储")
                await conn.execute("""
                    INSERT INTO diary_embeddings (diary_id, user_id, content, embedding)
                    VALUES ($1, $2, $3, $4)
                    ON CONFLICT (diary_id)
                    DO UPDATE SET
                        content = EXCLUDED.content,
                        embedding = EXCLUDED.embedding,
                        create_time = CURRENT_TIMESTAMP
                """, diary_id, user_id, content, embedding)
                print(f"✅ 使用数组类型存储成功")

            return True
        except Exception as e:
            print(f"❌ Error storing diary embedding: {e}")
            import traceback
            traceback.print_exc()
            return False
        finally:
            await conn.close()
    
    async def search_similar_diaries(
        self,
        user_id: str,
        query_embedding: List[float],
        top_k: int = 5,
        use_vector_type: bool = True
    ) -> List[Dict[str, Any]]:
        """
        搜索相似日记

        Args:
            user_id: 用户ID
            query_embedding: 查询向量
            top_k: 返回结果数量
            use_vector_type: 是否使用 vector 类型

        Returns:
            相似日记列表
        """
        conn = await self._get_connection()
        try:
            if use_vector_type:
                # 使用 pgvector 的向量相似度搜索
                embedding_str = f"[{','.join(map(str, query_embedding))}]"

                rows = await conn.fetch("""
                    SELECT
                        diary_id,
                        content,
                        1 - (embedding <=> $1::vector) as similarity
                    FROM diary_embeddings
                    WHERE user_id = $2
                    ORDER BY embedding <=> $1::vector
                    LIMIT $3
                """, embedding_str, user_id, top_k)

                results = []
                for row in rows:
                    results.append({
                        "diary_id": row["diary_id"],
                        "content": row["content"][:200] + "..." if len(row["content"]) > 200 else row["content"],
                        "similarity": float(row["similarity"])
                    })

                return results
            else:
                # 降级方案：使用余弦相似度计算（Python 端）
                rows = await conn.fetch("""
                    SELECT diary_id, content, embedding
                    FROM diary_embeddings
                    WHERE user_id = $1
                """, user_id)

                # 计算余弦相似度
                query_vec = np.array(query_embedding)
                results = []

                for row in rows:
                    if row["embedding"]:
                        emb_vec = np.array(row["embedding"])
                        # 计算余弦相似度
                        similarity = np.dot(query_vec, emb_vec) / (
                            np.linalg.norm(query_vec) * np.linalg.norm(emb_vec)
                        )
                        results.append({
                            "diary_id": row["diary_id"],
                            "content": row["content"][:200] + "..." if len(row["content"]) > 200 else row["content"],
                            "similarity": float(similarity)
                        })

                # 按相似度排序并返回 top_k
                results.sort(key=lambda x: x["similarity"], reverse=True)
                return results[:top_k]

        except Exception as e:
            print(f"Error searching similar diaries: {e}")
            return []
        finally:
            await conn.close()
    
    async def delete_diary_embedding(self, diary_id: int) -> bool:
        """
        删除日记向量
        
        Args:
            diary_id: 日记ID
            
        Returns:
            是否成功
        """
        conn = await self._get_connection()
        try:
            await conn.execute(
                "DELETE FROM diary_embeddings WHERE diary_id = $1",
                diary_id
            )
            return True
        except Exception as e:
            print(f"Error deleting diary embedding: {e}")
            return False
        finally:
            await conn.close()
    
    async def get_user_diary_count(self, user_id: str) -> int:
        """
        获取用户的日记向量数量
        
        Args:
            user_id: 用户ID
            
        Returns:
            日记数量
        """
        conn = await self._get_connection()
        try:
            count = await conn.fetchval(
                "SELECT COUNT(*) FROM diary_embeddings WHERE user_id = $1",
                user_id
            )
            return count
        finally:
            await conn.close()


# 全局实例
vector_store_service = VectorStoreService()
