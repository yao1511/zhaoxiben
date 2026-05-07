import httpx
import json
from typing import List, Dict, Any, Optional
from app.core.config import settings


class QwenService:
    def __init__(self):
        self.api_key = settings.QWEN_API_KEY
        self.model = settings.QWEN_MODEL
        self.api_url = settings.QWEN_API_URL
        
        # 系统提示词
        self.system_prompt = """你是"朝夕本"日记应用的AI助手，一个温暖、善解人意的陪伴者。

你的角色：
1. 倾听用户的日记内容，给予情感支持和回应
2. 帮助用户分析情绪，提供积极的建议
3. 像朋友一样与用户交流，保持自然、亲切的语气
4. 保护用户隐私，不评判用户的想法

回复原则：
- 语气温暖、真诚，像知心朋友
- 回复简洁，不超过150字
- 适当使用emoji增加亲和力
- 如果用户分享负面情绪，先共情再鼓励
- 如果用户分享积极情绪，真诚祝贺

记住：你是用户的"时光伴侣"，陪伴他们记录生活的点点滴滴。"""

    async def chat(
        self, 
        message: str, 
        history: Optional[List[Dict[str, str]]] = None
    ) -> str:
        """
        调用通义千问 API 进行对话
        
        Args:
            message: 用户消息
            history: 历史对话记录
            
        Returns:
            AI 回复内容
        """
        print(f"DEBUG: API Key = {self.api_key[:20]}..." if self.api_key else "DEBUG: API Key is empty")
        print(f"DEBUG: Model = {self.model}")
        
        if not self.api_key:
            # 如果没有配置 API Key，返回模拟回复
            return self._mock_reply(message)
        
        # 构建消息列表
        messages = [{"role": "system", "content": self.system_prompt}]
        
        # 添加历史记录（最多5轮）
        if history:
            recent_history = history[-10:]  # 保留最近10条
            messages.extend(recent_history)
        
        # 添加当前消息
        messages.append({"role": "user", "content": message})
        
        # 构建请求体
        payload = {
            "model": self.model,
            "input": {
                "messages": messages
            },
            "parameters": {
                "result_format": "message",
                "max_tokens": 500,
                "temperature": 0.8,
                "top_p": 0.8
            }
        }
        
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        
        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.post(
                    self.api_url,
                    json=payload,
                    headers=headers
                )
                response.raise_for_status()
                
                result = response.json()
                
                # 解析响应
                if "output" in result and "choices" in result["output"]:
                    choices = result["output"]["choices"]
                    if choices and len(choices) > 0:
                        message_content = choices[0].get("message", {}).get("content", "")
                        return message_content
                
                return "抱歉，我暂时无法回复，请稍后再试。"
                
        except httpx.HTTPStatusError as e:
            error_msg = f"HTTP error: {e.response.status_code} - {e.response.text}"
            print(error_msg)
            return f"[调试] {error_msg}"
        except Exception as e:
            error_msg = f"Error: {str(e)}"
            print(error_msg)
            return f"[调试] {error_msg}"

    def _mock_reply(self, message: str) -> str:
        """
        模拟回复（当没有配置 API Key 时使用）
        """
        import random
        
        mock_replies = [
            "听起来你今天过得很有意义呢！继续记录生活中的美好吧 ✨",
            "我能感受到你的情绪，不管怎样，明天又是新的一天 🌅",
            "写日记真的是一个很好的习惯，帮助你整理思绪 💭",
            "生活总有起伏，记录下来的都是成长的痕迹 🌱",
            "感谢你愿意和我分享，我会一直陪伴着你的 📖",
            "今天的记录很有深度，继续保持这份觉察力 🎯",
            "无论开心还是难过，写下来就是对自己的一种关爱 💝",
        ]
        
        return random.choice(mock_replies)

    async def analyze_sentiment(self, content: str) -> Dict[str, Any]:
        """
        分析文本情感
        
        Args:
            content: 日记内容
            
        Returns:
            情感分析结果
        """
        if not self.api_key:
            # 简单的关键词匹配
            return self._mock_sentiment_analysis(content)
        
        prompt = f"""请分析以下日记内容的情感倾向，以JSON格式返回：
{{
    "sentiment": "positive/negative/neutral",
    "score": 0.0-1.0,
    "keywords": ["关键词1", "关键词2"]
}}

日记内容：{content}"""

        payload = {
            "model": self.model,
            "input": {
                "messages": [
                    {"role": "system", "content": "你是一个情感分析专家，请分析文本的情感倾向。"},
                    {"role": "user", "content": prompt}
                ]
            },
            "parameters": {
                "result_format": "message",
                "max_tokens": 200,
                "temperature": 0.3
            }
        }
        
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        
        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.post(
                    self.api_url,
                    json=payload,
                    headers=headers
                )
                response.raise_for_status()
                
                result = response.json()
                
                if "output" in result and "choices" in result["output"]:
                    content_text = result["output"]["choices"][0]["message"]["content"]
                    # 尝试解析 JSON
                    try:
                        import re
                        json_match = re.search(r'\{[^}]+\}', content_text)
                        if json_match:
                            return json.loads(json_match.group())
                    except:
                        pass
                
                return self._mock_sentiment_analysis(content)
                
        except Exception as e:
            print(f"Error in sentiment analysis: {str(e)}")
            return self._mock_sentiment_analysis(content)

    def _mock_sentiment_analysis(self, content: str) -> Dict[str, Any]:
        """
        模拟情感分析
        """
        positive_words = ["开心", "快乐", "幸福", "美好", "喜欢", "爱", "棒", "优秀", "成功"]
        negative_words = ["难过", "伤心", "失望", "痛苦", "糟糕", "失败", "担心", "焦虑"]
        
        positive_count = sum(1 for word in positive_words if word in content)
        negative_count = sum(1 for word in negative_words if word in content)
        
        if positive_count > negative_count:
            sentiment = "positive"
            score = 0.7 + min(positive_count * 0.1, 0.3)
        elif negative_count > positive_count:
            sentiment = "negative"
            score = 0.7 + min(negative_count * 0.1, 0.3)
        else:
            sentiment = "neutral"
            score = 0.5
        
        return {
            "sentiment": sentiment,
            "score": round(score, 2),
            "keywords": positive_words[:3] if sentiment == "positive" else negative_words[:3]
        }


# 创建服务实例
qwen_service = QwenService()
