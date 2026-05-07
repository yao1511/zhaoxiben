from typing import List, Dict, Any
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc, func
from app.core.database import ChatHistory
from app.services.qwen_service import qwen_service


class ChatService:
    
    @staticmethod
    async def get_chat_history(
        db: AsyncSession, 
        user_id: str, 
        limit: int = 10
    ) -> List[Dict[str, str]]:
        """
        获取用户的聊天记录
        
        Args:
            db: 数据库会话
            user_id: 用户ID
            limit: 返回记录数量
            
        Returns:
            格式化的聊天记录列表
        """
        result = await db.execute(
            select(ChatHistory)
            .where(ChatHistory.user_id == user_id)
            .order_by(desc(ChatHistory.create_time))
            .limit(limit)
        )
        
        messages = result.scalars().all()
        
        # 转换为通义千问格式
        formatted_messages = []
        for msg in reversed(messages):  # 按时间正序
            role = "user" if msg.role == "user" else "assistant"
            formatted_messages.append({
                "role": role,
                "content": msg.content
            })
        
        return formatted_messages
    
    @staticmethod
    async def save_message(
        db: AsyncSession,
        user_id: str,
        role: str,
        content: str
    ) -> ChatHistory:
        """
        保存聊天记录
        
        Args:
            db: 数据库会话
            user_id: 用户ID
            role: 角色（user/assistant）
            content: 消息内容
            
        Returns:
            保存的记录
        """
        chat_message = ChatHistory(
            user_id=user_id,
            role=role,
            content=content
        )
        
        db.add(chat_message)
        await db.commit()
        await db.refresh(chat_message)
        
        return chat_message
    
    @staticmethod
    async def chat(
        db: AsyncSession,
        user_id: str,
        message: str
    ) -> str:
        """
        处理用户消息并返回 AI 回复
        
        Args:
            db: 数据库会话
            user_id: 用户ID
            message: 用户消息
            
        Returns:
            AI 回复内容
        """
        # 保存用户消息
        await ChatService.save_message(db, user_id, "user", message)
        
        # 获取历史记录
        history = await ChatService.get_chat_history(db, user_id, limit=10)
        
        # 调用 AI 服务
        reply = await qwen_service.chat(message, history)
        
        # 保存 AI 回复
        await ChatService.save_message(db, user_id, "assistant", reply)
        
        return reply
    
    @staticmethod
    async def get_chat_list(
        db: AsyncSession,
        user_id: str,
        page: int = 1,
        page_size: int = 20
    ) -> Dict[str, Any]:
        """
        获取聊天列表（分页）
        
        Args:
            db: 数据库会话
            user_id: 用户ID
            page: 页码
            page_size: 每页数量
            
        Returns:
            聊天记录和总数
        """
        # 获取总数
        count_result = await db.execute(
            select(func.count(ChatHistory.id))
            .where(ChatHistory.user_id == user_id)
        )
        total = count_result.scalar()
        
        # 获取分页数据
        offset = (page - 1) * page_size
        result = await db.execute(
            select(ChatHistory)
            .where(ChatHistory.user_id == user_id)
            .order_by(desc(ChatHistory.create_time))
            .offset(offset)
            .limit(page_size)
        )
        
        messages = result.scalars().all()

        # 转换为字典列表
        message_list = []
        for msg in messages:
            message_list.append({
                "id": msg.id,
                "user_id": msg.user_id,
                "role": msg.role,
                "content": msg.content,
                "create_time": msg.create_time.isoformat() if msg.create_time else None
            })

        return {
            "messages": message_list,
            "total": total,
            "page": page,
            "page_size": page_size
        }
    
    @staticmethod
    async def clear_history(db: AsyncSession, user_id: str) -> bool:
        """
        清空用户聊天记录
        
        Args:
            db: 数据库会话
            user_id: 用户ID
            
        Returns:
            是否成功
        """
        from sqlalchemy import delete
        
        await db.execute(
            delete(ChatHistory)
            .where(ChatHistory.user_id == user_id)
        )
        await db.commit()
        
        return True


# 创建服务实例
chat_service = ChatService()
