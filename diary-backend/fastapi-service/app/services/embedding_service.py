import httpx
import numpy as np
from typing import List
from app.core.config import settings


class EmbeddingService:
    """Embedding 服务，用于将文本转换为向量"""
    
    def __init__(self):
        self.api_key = settings.QWEN_API_KEY
        self.embedding_model = "text-embedding-v2"
        self.embedding_url = "https://dashscope.aliyuncs.com/api/v1/services/embeddings/text-embedding/text-embedding"
        
    async def get_embedding(self, text: str) -> List[float]:
        """
        获取文本的 embedding 向量
        
        Args:
            text: 输入文本
            
        Returns:
            向量列表（1536维）
        """
        if not self.api_key:
            # 如果没有 API Key，返回随机向量（仅用于测试）
            return self._mock_embedding(text)
        
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        
        payload = {
            "model": self.embedding_model,
            "input": {
                "texts": [text]
            },
            "parameters": {
                "text_type": "document"
            }
        }
        
        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.post(
                    self.embedding_url,
                    json=payload,
                    headers=headers
                )
                response.raise_for_status()
                
                result = response.json()
                
                # 解析响应
                if "output" in result and "embeddings" in result["output"]:
                    embeddings = result["output"]["embeddings"]
                    if embeddings and len(embeddings) > 0:
                        return embeddings[0]["embedding"]
                
                raise Exception("Invalid response format from embedding API")
                
        except Exception as e:
            print(f"Embedding API error: {e}")
            # 出错时返回 mock embedding
            return self._mock_embedding(text)
    
    async def get_embeddings(self, texts: List[str]) -> List[List[float]]:
        """
        批量获取文本的 embedding 向量
        
        Args:
            texts: 输入文本列表
            
        Returns:
            向量列表的列表
        """
        if not self.api_key:
            return [self._mock_embedding(text) for text in texts]
        
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        
        payload = {
            "model": self.embedding_model,
            "input": {
                "texts": texts
            },
            "parameters": {
                "text_type": "document"
            }
        }
        
        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.post(
                    self.embedding_url,
                    json=payload,
                    headers=headers
                )
                response.raise_for_status()
                
                result = response.json()
                
                if "output" in result and "embeddings" in result["output"]:
                    embeddings = result["output"]["embeddings"]
                    return [item["embedding"] for item in embeddings]
                
                raise Exception("Invalid response format from embedding API")
                
        except Exception as e:
            print(f"Embedding API error: {e}")
            return [self._mock_embedding(text) for text in texts]
    
    def _mock_embedding(self, text: str) -> List[float]:
        """
        生成 mock embedding（基于文本哈希，保证相同文本产生相同向量）
        
        Args:
            text: 输入文本
            
        Returns:
            1536维向量
        """
        # 使用文本的哈希值作为随机种子
        import hashlib
        seed = int(hashlib.md5(text.encode()).hexdigest(), 16) % (2**32)
        np.random.seed(seed)
        
        # 生成归一化的随机向量
        vector = np.random.randn(1536)
        vector = vector / np.linalg.norm(vector)
        
        return vector.tolist()


# 全局实例
embedding_service = EmbeddingService()
