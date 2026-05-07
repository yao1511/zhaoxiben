#!/usr/bin/env python3
"""
清空所有数据脚本
谨慎使用！
"""

import asyncio
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker
from sqlalchemy import text

DATABASE_URL = "postgresql+asyncpg://postgres:123456@localhost:5432/diary_db"


async def clear_all_data():
    """清空所有表数据"""
    engine = create_async_engine(DATABASE_URL, echo=False)
    async_session = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
    
    async with async_session() as session:
        print("⚠️  警告：即将清空以下表的所有数据：")
        print("  - diaries (日记表)")
        print("  - diary_embeddings (向量表)")
        print("  - chat_history (聊天记录)")
        print("  - user_stats (用户统计)")
        print("  - users (用户表)")
        print()
        
        confirm = input("确认清空所有数据? 输入 'yes' 继续: ")
        
        if confirm != 'yes':
            print("❌ 操作已取消")
            return
        
        try:
            # 清空向量表
            await session.execute(text("TRUNCATE TABLE diary_embeddings RESTART IDENTITY CASCADE"))
            print("✅ 已清空 diary_embeddings")
            
            # 清空日记表
            await session.execute(text("TRUNCATE TABLE diaries RESTART IDENTITY CASCADE"))
            print("✅ 已清空 diaries")
            
            # 清空聊天记录
            await session.execute(text("TRUNCATE TABLE chat_history RESTART IDENTITY CASCADE"))
            print("✅ 已清空 chat_history")
            
            # 清空用户统计
            await session.execute(text("TRUNCATE TABLE user_stats RESTART IDENTITY CASCADE"))
            print("✅ 已清空 user_stats")
            
            # 清空用户表
            await session.execute(text("TRUNCATE TABLE users RESTART IDENTITY CASCADE"))
            print("✅ 已清空 users")
            
            await session.commit()
            print()
            print("=" * 60)
            print("✅ 所有数据已清空！")
            print("=" * 60)
            
        except Exception as e:
            print(f"❌ 错误: {e}")
            await session.rollback()
        
    await engine.dispose()


async def clear_diaries_only():
    """只清空日记数据（保留用户）"""
    engine = create_async_engine(DATABASE_URL, echo=False)
    async_session = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
    
    async with async_session() as session:
        print("⚠️  即将清空日记数据（保留用户账号）")
        confirm = input("确认清空? 输入 'yes' 继续: ")
        
        if confirm != 'yes':
            print("❌ 操作已取消")
            return
        
        try:
            # 清空向量表
            await session.execute(text("TRUNCATE TABLE diary_embeddings RESTART IDENTITY CASCADE"))
            print("✅ 已清空 diary_embeddings")
            
            # 清空日记表
            await session.execute(text("TRUNCATE TABLE diaries RESTART IDENTITY CASCADE"))
            print("✅ 已清空 diaries")
            
            # 清空聊天记录
            await session.execute(text("TRUNCATE TABLE chat_history RESTART IDENTITY CASCADE"))
            print("✅ 已清空 chat_history")
            
            # 重置用户统计
            await session.execute(text("UPDATE user_stats SET total_diaries = 0, total_words = 0, streak_days = 0"))
            print("✅ 已重置用户统计")
            
            await session.commit()
            print()
            print("=" * 60)
            print("✅ 日记数据已清空，用户账号保留！")
            print("=" * 60)
            
        except Exception as e:
            print(f"❌ 错误: {e}")
            await session.rollback()
        
    await engine.dispose()


async def main():
    """主函数"""
    print("=" * 60)
    print("数据库清理工具")
    print("=" * 60)
    print()
    print("1. 清空所有数据（包括用户账号）")
    print("2. 只清空日记数据（保留用户账号）")
    print("3. 取消")
    print()
    
    choice = input("请选择操作 (1/2/3): ").strip()
    
    if choice == '1':
        await clear_all_data()
    elif choice == '2':
        await clear_diaries_only()
    else:
        print("❌ 操作已取消")


if __name__ == "__main__":
    asyncio.run(main())
