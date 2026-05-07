#!/usr/bin/env python3
"""
批量生成测试日记数据并插入数据库
用于测试 RAG 功能
支持使用网络爬取的真实日记
"""

import asyncio
import random
from datetime import datetime, timedelta
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker
from sqlalchemy import text
import uuid

# 导入日记爬虫
from diary_crawler import get_diaries

# 数据库配置
DATABASE_URL = "postgresql+asyncpg://postgres:123456@localhost:5432/diary_db"

# 测试用户ID（需要先使用账密登录获取）
TEST_USER_ID = "user_d55091e88c7d4f40"

# 是否使用网络日记
USE_WEB_DIARIES = True  # 设置为 True 使用网络日记，False 使用生成日记

# 日记主题和模板（备用）
DIARY_TOPICS = [
    "工作", "学习", "生活", "旅行", "美食", "运动", "读书", "电影",
    "音乐", "朋友", "家人", "爱情", "心情", "健康", "购物", "游戏",
    "编程", "项目", "会议", "计划", "总结", "感悟", "梦想", "目标"
]

DIARY_TEMPLATES = [
    # 工作相关
    "今天在公司完成了{task}，感觉很有成就感。{detail}。明天继续努力！",
    "上午开了一个{meeting}，讨论了{topic}，收获很大。",
    "项目进展{progress}，{issue}还需要解决。",
    "今天加班到{time}，虽然累但是值得。{feeling}",

    # 学习相关
    "今天学习了{subject}，{content}让我印象深刻。",
    "读了《{book}》的{chapter}章，{thought}。",
    "看了一个关于{topic}的教程，学到了{skill}。",
    "今天练习了{skill}，感觉{feeling}。",

    # 生活相关
    "今天天气{weather}，{activity}。",
    "早上{time}起床，{routine}。",
    "晚上和朋友去了{place}，{experience}。",
    "今天尝试了{food}，味道{feeling}。",

    # 情感相关
    "今天心情{mood}，因为{reason}。",
    "想起了{person}，{memory}。",
    "今天和{person}{activity}，感觉{feeling}。",
    "有些事情让我{emotion}，但我会{action}。",

    # 旅行相关
    "今天去了{place}，{scenery}。",
    "在{city}的{place}玩了一天，{experience}。",
    "旅行中遇到了{event}，{feeling}。",
    "明天要去{place}，期待{expectation}。",

    # 健康运动
    "今天{exercise}了{duration}，{feeling}。",
    "早上{activity}，感觉身体{feeling}。",
    "今天饮食{diet}，{thought}。",
    "睡眠质量{quality}，{reason}。",

    # 兴趣爱好
    "今天玩了{game}，{experience}。",
    "看了一部电影《{movie}》，{review}。",
    "听了{artist}的歌，{feeling}。",
    "画了一幅画，{content}，{feeling}。",
]

# 填充内容
FILL_CONTENT = {
    "task": ["前端页面优化", "API接口开发", "数据库设计", "需求文档", "代码重构", "Bug修复", "性能优化"],
    "detail": ["领导表扬了我", "学到了新技术", "解决了难题", "团队协作很愉快", "效率提升了很多"],
    "meeting": ["项目周会", "需求评审会", "技术分享会", "季度总结会", "头脑风暴"],
    "topic": ["产品规划", "技术架构", "用户体验", "市场推广", "团队建设"],
    "progress": ["顺利", "有点慢", "按计划进行", "超前完成", "遇到瓶颈"],
    "issue": ["性能问题", "兼容性问题", "需求变更", "资源不足", "沟通问题"],
    "time": ["晚上9点", "深夜11点", "凌晨1点", "傍晚6点", "中午12点"],
    "feeling": ["很有成就感", "有点累", "非常开心", "有些焦虑", "充满希望", "平静满足"],
    "subject": ["Python编程", "机器学习", "前端开发", "数据库设计", "项目管理"],
    "content": ["面向对象的思想", "异步编程", "数据结构设计", "算法优化", "框架原理"],
    "book": ["活着", "百年孤独", "三体", "人类简史", "深度学习", "设计模式", "算法导论"],
    "chapter": ["第一", "第二", "第三", "第四", "第五"],
    "thought": ["深受启发", "感触颇深", "引发思考", "值得反复阅读", "学到了很多"],
    "skill": ["吉他", "摄影", "绘画", "写作", "游泳", "跑步", "瑜伽"],
    "weather": ["晴朗", "多云", "小雨", "阴天", "阳光明媚", "微风拂面"],
    "activity": ["去公园散步", "在家看书", "逛街购物", "看电影", "去健身房"],
    "routine": ["做了早餐", "晨跑5公里", "冥想15分钟", "阅读30分钟", "规划了一天的工作"],
    "place": ["咖啡馆", "书店", "餐厅", "电影院", "商场", "公园", "博物馆"],
    "experience": ["聊了很多有趣的话题", "度过了一个愉快的下午", "发现了很多新鲜事", "感觉特别放松"],
    "food": ["新开的日料", "自己做的蛋糕", "火锅", "烧烤", "意大利面", "寿司"],
    "mood": ["很好", "一般", "有点低落", "兴奋", "平静", "焦虑"],
    "reason": ["完成了一个重要任务", "和朋友聊天", "看到了喜欢的内容", "遇到了困难", "天气很好"],
    "person": ["父母", "老朋友", "同事", "老师", "初恋", "室友"],
    "memory": [ "想起了很多往事", "那些日子真美好", "有些遗憾", "充满感激", "想再见一面"],
    "emotion": ["难过", "生气", "失望", "困惑", "紧张"],
    "action": ["积极面对", "调整心态", "寻求帮助", "冷静思考", "继续努力"],
    "scenery": ["风景很美", "人很多", "很有特色", "让人流连忘返", "拍了很多照片"],
    "city": ["北京", "上海", "杭州", "成都", "西安", "厦门", "大理"],
    "event": ["有趣的人", "意外的事", "美丽的风景", "好吃的食物", "感人的故事"],
    "expectation": ["看到美丽的风景", "品尝当地美食", "认识新朋友", "放松心情", "收获满满"],
    "exercise": ["跑步", "游泳", "健身", "瑜伽", "骑行", "打球"],
    "duration": ["30分钟", "1小时", "45分钟", "2小时", "20分钟"],
    "diet": ["很健康", "有点油腻", "营养均衡", "吃了太多零食", "规律正常"],
    "quality": ["很好", "一般", "不太好", "很差", "恢复得很好"],
    "game": ["王者荣耀", "原神", "塞尔达", "动物森友会", "我的世界"],
    "movie": ["肖申克的救赎", "阿甘正传", "盗梦空间", "星际穿越", "千与千寻"],
    "artist": ["周杰伦", "林俊杰", "陈奕迅", "Taylor Swift", "Ed Sheeran"],
    "review": ["非常精彩", "感人至深", "引人深思", "视觉效果很棒", "剧情紧凑"],
}


def generate_diary_content(target_length=200):
    """生成一篇日记内容，目标字数200字左右"""
    # 组合多个模板来达到目标字数
    content_parts = []
    current_length = 0

    # 开头
    opening = random.choice([
        "今天是", "今天是", "今天是", "今天是", "今天是"
    ]) + generate_date_description() + "，"
    content_parts.append(opening)
    current_length += len(opening)

    # 主体内容 - 组合2-3个段落
    paragraphs = random.sample(DIARY_TEMPLATES, k=random.randint(2, 3))

    for template in paragraphs:
        # 替换模板中的占位符
        paragraph = template
        for key, values in FILL_CONTENT.items():
            if "{" + key + "}" in paragraph:
                paragraph = paragraph.replace("{" + key + "}", random.choice(values))

        # 添加细节描述
        detail = random.choice([
            "整个过程让我",
            "回想起来",
            "特别的是",
            "值得一提的是",
            "让我印象深刻的是",
        ]) + random.choice([
            "学到了很多东西。",
            "感受到了生活的美好。",
            "明白了坚持的意义。",
            "体会到了努力的价值。",
            "收获了意外的惊喜。",
        ])

        paragraph += detail
        content_parts.append(paragraph)
        current_length += len(paragraph)

        # 如果已经达到目标字数，停止添加
        if current_length >= target_length - 30:
            break

    # 结尾
    ending = random.choice([
        " 今天真是充实而有意义的一天！",
        " 希望明天也能像今天一样美好。",
        " 记录下这些美好的瞬间，留作回忆。",
        " 生活就是这样，充满惊喜和感动。",
        " 继续努力，期待明天会更好！",
        " 感恩今天遇到的一切，明天继续加油！",
    ])
    content_parts.append(ending)

    content = "".join(content_parts)

    # 如果字数不够，再补充一些内容
    while len(content) < target_length - 20:
        extra = random.choice([
            " 晚上回到家，回想今天发生的一切，感觉特别满足。",
            " 和朋友分享了今天的经历，大家都觉得很棒。",
            " 这样的时光总是过得特别快，但每一刻都很珍贵。",
            " 虽然有点累，但内心充满了成就感和幸福感。",
        ])
        content += extra

    return content


def generate_date_description():
    """生成日期描述"""
    return random.choice([
        "一个普通的工作日",
        "阳光明媚的早晨",
        "略带凉意的清晨",
        "微风拂面的下午",
        "星光璀璨的夜晚",
        "阴雨绵绵的一天",
        "充满活力的早上",
        "宁静祥和的一天",
    ])


def generate_diary_date(index, total=100):
    """生成日记日期，分散在过去3个月内"""
    end_date = datetime.now()
    start_date = end_date - timedelta(days=90)  # 过去3个月

    # 均匀分布
    days_offset = int((90 * index) / total)
    diary_date = start_date + timedelta(days=days_offset)

    # 添加随机时间
    hour = random.randint(7, 23)
    minute = random.randint(0, 59)
    diary_date = diary_date.replace(hour=hour, minute=minute)

    return diary_date


def generate_mood():
    """生成心情"""
    return random.choice(["开心", "平静", "兴奋", "满足", "疲惫", "焦虑", "期待", "感恩"])


def generate_weather():
    """生成天气"""
    return random.choice(["晴天", "多云", "阴天", "小雨", "晴朗", "微风"])


async def insert_and_index_diaries(user_id: str, count: int = 100, use_web: bool = True):
    """批量插入日记到数据库并索引到向量库"""
    import httpx
    import time

    engine = create_async_engine(DATABASE_URL, echo=False)
    async_session = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

    async with async_session() as session:
        source = "网络日记" if use_web else "生成日记"
        print(f"开始为用户 {user_id} 获取 {count} 篇{source}...")

        # 获取日记内容
        if use_web:
            diaries_data = get_diaries(count, source="sample")  # 使用预设的真实日记样本
        else:
            diaries_data = None  # 将使用模板生成

        # 创建 HTTP 客户端
        async with httpx.AsyncClient() as client:
            for i in range(count):
                # 获取日记内容
                if use_web and diaries_data:
                    diary_data = diaries_data[i % len(diaries_data)]
                    content = diary_data["content"]
                    # 根据内容推断 mood
                    mood = infer_mood_from_content(content)
                else:
                    content = generate_diary_content()
                    mood = generate_mood()

                create_time = generate_diary_date(i, count)
                weather = generate_weather()
                word_count = len(content)

                # 生成唯一的 diary_id (使用雪花ID算法风格的整数)
                diary_id = int((time.time() * 1000) + random.randint(1000, 9999))

                # 插入日记
                query = text("""
                    INSERT INTO diaries (id, user_id, content, weather, mood, word_count, is_public, create_time, update_time, deleted)
                    VALUES (:id, :user_id, :content, :weather, :mood, :word_count, false, :create_time, :update_time, 0)
                """)

                await session.execute(query, {
                    "id": diary_id,
                    "user_id": user_id,
                    "content": content,
                    "weather": weather,
                    "mood": mood,
                    "word_count": word_count,
                    "create_time": create_time,
                    "update_time": create_time
                })

                # 立即索引到向量库
                try:
                    response = await client.post(
                        "http://localhost:8000/v1/rag/index",
                        json={"diary_id": diary_id, "user_id": user_id, "content": content},
                        timeout=5.0
                    )
                    if response.status_code != 200:
                        print(f"  ⚠️  日记 {diary_id} 索引失败: {response.text}")
                except Exception as e:
                    print(f"  ⚠️  日记 {diary_id} 索引请求失败: {e}")

                if (i + 1) % 10 == 0:
                    print(f"  已处理 {i + 1}/{count} 篇日记...")

            await session.commit()
            print(f"✅ 成功插入并索引 {count} 篇{source}！")

    await engine.dispose()


def infer_mood_from_content(content: str) -> str:
    """根据内容推断心情"""
    positive_words = ["开心", "快乐", "幸福", "满足", "充实", "美好", "棒", "优秀", "成功", "喜欢", "爱"]
    negative_words = ["难过", "伤心", "失望", "累", "疲惫", "焦虑", "担心", "烦恼", "痛苦", "郁闷"]

    positive_count = sum(1 for word in positive_words if word in content)
    negative_count = sum(1 for word in negative_words if word in content)

    if positive_count > negative_count:
        return random.choice(["开心", "满足", "充实", "感恩"])
    elif negative_count > positive_count:
        return random.choice(["疲惫", "焦虑", "平静", "思考"])
    else:
        return random.choice(["平静", "一般", "放松", "日常"])


async def index_diaries_for_rag(user_id: str):
    """调用 FastAPI 接口将日记索引到向量库"""
    import httpx

    print("\n开始索引日记到向量库...")

    async with httpx.AsyncClient() as client:
        try:
            response = await client.post(
                "http://localhost:8000/v1/rag/index",
                json={"user_id": user_id}
            )
            if response.status_code == 200:
                result = response.json()
                print(f"✅ RAG 索引完成: {result}")
            else:
                print(f"❌ 索引失败: {response.text}")
        except Exception as e:
            print(f"❌ 索引请求失败: {e}")


async def main():
    """主函数"""
    print("=" * 60)
    print("日记批量生成工具")
    print("=" * 60)

    # 获取用户ID
    user_id = input(f"请输入用户ID (默认: {TEST_USER_ID}): ").strip()
    if not user_id:
        user_id = TEST_USER_ID

    # 获取日记数量
    count_input = input("请输入要生成的日记数量 (默认: 100): ").strip()
    count = int(count_input) if count_input else 100

    # 选择日记来源
    use_web_input = input("是否使用网络日记 (y/n, 默认: y): ").strip().lower()
    use_web = use_web_input != 'n'

    print(f"\n将为用户 {user_id} 生成 {count} 篇测试日记\n")

    # 生成并插入日记（同时索引到向量库）
    await insert_and_index_diaries(user_id, count, use_web)

    print("\n" + "=" * 60)
    print("完成！现在可以使用 RAG 功能测试了。")
    print("=" * 60)


if __name__ == "__main__":
    asyncio.run(main())
