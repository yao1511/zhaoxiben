#!/usr/bin/env python3
"""
检查和修复日记的user_id
"""

import asyncio
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker
from sqlalchemy import text

DATABASE_URL = "postgresql+asyncpg://postgres:123456@localhost:5432/diary_db"


async def list_users():
    """列出所有用户"""
    engine = create_async_engine(DATABASE_URL, echo=False)
    async_session = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
    
    async with async_session() as session:
        # 查询所有用户
        result = await session.execute(text("""
            SELECT user_id, nickname, login_type, create_time 
            FROM users 
            ORDER BY create_time DESC
        """))
        users = result.fetchall()
        
        print("=" * 80)
        print("数据库中的用户列表：")
        print("=" * 80)
        for user in users:
            print(f"User ID: {user.user_id}")
            print(f"  昵称: {user.nickname}")
            print(f"  登录类型: {user.login_type}")
            print(f"  创建时间: {user.create_time}")
            print("-" * 80)
        
        return users


async def list_diaries():
    """列出所有日记及其user_id"""
    engine = create_async_engine(DATABASE_URL, echo=False)
    async_session = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
    
    async with async_session() as session:
        # 查询日记统计
        result = await session.execute(text("""
            SELECT user_id, COUNT(*) as diary_count 
            FROM diaries 
            WHERE deleted = 0
            GROUP BY user_id
            ORDER BY diary_count DESC
        """))
        stats = result.fetchall()
        
        print("\n" + "=" * 80)
        print("日记分布统计：")
        print("=" * 80)
        for stat in stats:
            print(f"User ID: {stat.user_id}")
            print(f"  日记数量: {stat.diary_count}")
            print("-" * 80)
        
        return stats


async def update_diaries_user_id(old_user_id: str, new_user_id: str):
    """更新日记的user_id"""
    engine = create_async_engine(DATABASE_URL, echo=False)
    async_session = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
    
    async with async_session() as session:
        # 更新日记的user_id
        result = await session.execute(text("""
            UPDATE diaries 
            SET user_id = :new_user_id
            WHERE user_id = :old_user_id AND deleted = 0
        """), {"old_user_id": old_user_id, "new_user_id": new_user_id})
        
        await session.commit()
        
        print(f"\n✅ 已将 {result.rowcount} 篇日记从 {old_user_id} 转移到 {new_user_id}")


async def main():
    """主函数"""
    print("日记 User ID 检查和修复工具")
    print("=" * 80)
    
    # 列出所有用户
    users = await list_users()
    
    # 列出日记分布
    diaries = await list_diaries()
    
    if not users:
        print("\n❌ 数据库中没有用户，请先注册或登录！")
        return
    
    if not diaries:
        print("\n❌ 数据库中没有日记！")
        return
    
    # 询问是否需要修复
    print("\n" + "=" * 80)
    fix = input("\n是否需要转移日记到另一个用户? (y/n): ").strip().lower()
    
    if fix == 'y':
        print("\n可用的用户ID：")
        for i, user in enumerate(users, 1):
            print(f"{i}. {user.user_id} ({user.nickname})")
        
        old_id = input("\n请输入源用户ID (要转移的日记所属用户): ").strip()
        new_id = input("请输入目标用户ID (要转移到的用户): ").strip()
        
        if old_id and new_id:
            confirm = input(f"\n确认将 {old_id} 的日记转移到 {new_id}? (y/n): ").strip().lower()
            if confirm == 'y':
                await update_diaries_user_id(old_id, new_id)
        else:
            print("❌ 用户ID不能为空！")
    
    print("\n完成！")


if __name__ == "__main__":
    asyncio.run(main())
