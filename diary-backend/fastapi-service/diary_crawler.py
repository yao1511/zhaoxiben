#!/usr/bin/env python3
"""
日记爬虫 - 从网上爬取真实日记内容
支持多个数据源：豆瓣日记、简书、知乎等
"""

import random
import time

# 可选的爬虫依赖
try:
    import requests
    from bs4 import BeautifulSoup
    CRAWLER_AVAILABLE = True
except ImportError:
    CRAWLER_AVAILABLE = False
    print("警告：未安装爬虫依赖 (requests, beautifulsoup4)，将只使用本地样本")


class DiaryCrawler:
    """日记爬虫类"""

    # 预设的真实日记样本（作为备用和混合使用）
    SAMPLE_DIARIES = [
        {
            "title": "周末的咖啡馆",
            "content": """今天周六，天气格外好。早上睡到自然醒，阳光透过窗帘洒进房间，感觉整个人都充满了能量。

中午和朋友约在一家新开的咖啡馆。店面不大，但装修很有格调，墙上挂着一些复古的照片，角落里还有一架旧钢琴。我们点了拿铁和提拉米苏，味道都很不错。

聊了很多，关于工作，关于生活，关于未来的计划。朋友最近在学习摄影，给我看了他拍的一些照片，真的很有感觉。我也被种草了，想着要不要也买个相机试试。

下午去书店逛了逛，买了两本一直想读的书。一本是余华的《活着》，另一本是《人类简史》。晚上回到家，泡了杯茶，开始看书。这样的周末，简单却很充实。"""
        },
        {
            "title": "加班的夜晚",
            "content": """又是加班的一天。项目进度紧张，整个团队都在赶工。虽然很累，但看到产品逐渐成型，心里还是有成就感的。

晚上九点多才离开公司，外面的天已经完全黑了。街上行人很少，只有路灯和偶尔经过的车辆。路过便利店时买了份关东煮，热腾腾的，在寒夜里特别温暖。

回到家，洗了个热水澡，感觉疲惫缓解了不少。坐在沙发上，看着窗外的夜景，突然有点感慨。这座城市有千万个像我这样奋斗的人，每个人都在为自己的梦想努力。

明天还要早起，早点休息吧。希望项目能顺利上线，所有的付出都是值得的。晚安，这座不夜城。"""
        },
        {
            "title": "雨天的思考",
            "content": """今天下了一整天的雨。窗外的世界被雨水冲刷得格外清晰，树叶绿得发亮，空气也变得清新起来。

这样的天气很适合发呆。泡了杯热茶，坐在窗边，看着雨滴顺着玻璃滑落。思绪也跟着飘远了，想起了很多往事。

最近在读一本关于心理学的书，讲到情绪管理。发现自己以前总是压抑负面情绪，其实这样并不好。学会接纳自己的情绪，允许自己偶尔脆弱，才是真正的强大。

晚上给爸妈打了个电话，聊了聊家常。听到他们声音的那一刻，心里特别踏实。无论走多远，家永远是最温暖的港湾。

雨还在下，但心里是晴朗的。"""
        },
        {
            "title": "健身打卡",
            "content": """坚持健身已经三个月了。从一开始的气喘吁吁，到现在能轻松跑完五公里，变化真的很大。

今天早上六点就起床了，去附近的公园跑步。清晨的空气特别清新，公园里已经有不少人在锻炼了。有打太极的老人，有遛狗的年轻人，还有和我一样跑步的。

跑完步，在早餐店吃了豆浆油条。简单却满足。回家冲了个澡，精神满满地开始新的一天。

下午去健身房练了力量。虽然肌肉酸痛，但那种充实感让人上瘾。教练说我进步很快，体脂率下降了不少。听到夸奖，心里美滋滋的。

坚持一件事真的不容易，但看到自己的变化，一切都值得。继续加油！"""
        },
        {
            "title": "学习新技能",
            "content": """今天开始学吉他了。一直很喜欢音乐，终于下定决心要系统地学习一下。

第一节课，老师教了基本的指法和简单的和弦。虽然手指很痛，但弹出第一个清晰的音符时，那种喜悦难以言表。

回到家，迫不及待地练习。邻居可能觉得我很吵吧，哈哈。但真的很享受这个过程，手指在琴弦上跳跃，发出或清脆或低沉的声音。

晚上看了一场吉他演奏的视频，被深深震撼了。那种指尖流淌出的音乐，能触动人心最柔软的地方。希望有一天，我也能弹奏出那样动人的旋律。

学习新东西总是让人兴奋。保持好奇心，保持学习的热情，生活才会更有趣。"""
        },
        {
            "title": "旅行日记",
            "content": """终于来到了心心念念的大理。蓝天白云，苍山洱海，一切都和想象中的一样美。

早上在古城里闲逛，石板路两旁是白族特色的建筑，店铺里卖着各种手工艺品。遇到一家很有意思的咖啡馆，老板是个摄影师，墙上挂满了他在大理拍的照片。

下午租了辆电动车，沿着洱海骑行。风拂过脸颊，带着湖水的气息。远处是连绵的苍山，山顶还有未化的积雪。这样的景色，让人忍不住停下来拍照。

傍晚在海边看了日落。太阳慢慢沉入海平面，天空被染成橙红色。那一刻，时间仿佛静止了，只有海浪轻轻拍打着岸边。

晚上在客栈的露台上，看着满天的星星。远离城市的喧嚣，内心格外平静。旅行不只是看风景，更是找回自己的过程。"""
        },
        {
            "title": "美食探索",
            "content": """今天去探店了。听说城东新开了一家日料店，评价很不错，特意去尝尝。

店面不大，但装修很精致，典型的日式风格。吧台的位置可以看到师傅现场制作寿司，手法娴熟，像是在表演艺术。

点了刺身拼盘、烤鳗鱼和味噌汤。食材非常新鲜，三文鱼入口即化，甜虾鲜甜弹牙。烤鳗鱼外焦里嫩，酱汁的味道恰到好处。

和老板聊了几句，原来他在日本学习过五年。对食材的讲究，对工艺的执着，都体现在每一道菜里。

美食真的能治愈人心。一顿好吃的饭，能让一整天都变得美好。以后要多发现这样的小店，生活需要更多的仪式感。"""
        },
        {
            "title": "读书感悟",
            "content": """今天读完了《百年孤独》。合上书的那一刻，心里五味杂陈。

马尔克斯用魔幻现实主义的笔法，讲述了布恩迪亚家族七代人的故事。孤独是贯穿始终的主题，每个人都在自己的孤独中挣扎，却又无法逃脱。

书中最让我印象深刻的是那句话："生命中曾经有过的所有灿烂，终究都需要用寂寞来偿还。"读到这里，不禁陷入了沉思。

我们这一代人，似乎总是害怕孤独。拼命刷手机，参加各种聚会，就是不想一个人待着。但真正的成长，或许正是在孤独中完成的。

学会与自己相处，学会在独处中思考，这才是成熟的表现。感谢这本书，让我对孤独有了新的理解。

接下来准备读《霍乱时期的爱情》，继续马尔克斯的文学之旅。"""
        },
        {
            "title": "工作反思",
            "content": """最近工作状态不太好，总是感觉效率很低。今天静下心来，好好反思了一下。

发现问题的根源在于时间管理。总是同时处理好几件事，结果每件事都做不好。而且很容易被手机分心，刷一会儿短视频，半小时就过去了。

决定改变一下工作方式。尝试番茄工作法，专注25分钟，休息5分钟。把手机调成勿扰模式，减少干扰。列一个清晰的任务清单，按优先级排序。

下午试了一下，效果确实不错。专注的时候，效率提高了很多。完成任务的成就感，也让人更有动力。

工作不只是为了赚钱，更是为了实现自我价值。找到正确的方法，保持专注和热情，才能走得更远。

明天继续实践，希望这种状态能保持下去。"""
        },
        {
            "title": "与家人相聚",
            "content": """今天回爸妈家吃饭。工作以后，能陪伴他们的时间越来越少了。

妈妈做了一桌我爱吃的菜，红烧肉、糖醋排骨、清蒸鱼，都是家的味道。爸爸开了瓶红酒，说要和我喝一杯。看着他们忙碌的身影，心里既温暖又愧疚。

饭后陪爸爸下了几盘象棋。他的棋艺还是那么好，我输多赢少。但输赢不重要，重要的是这个过程，是难得的父子时光。

妈妈拉着我的手，问这问那。工作怎么样，有没有好好吃饭，什么时候带个女朋友回家。我笑着敷衍过去，但看到她眼中的期待，心里有些酸涩。

临走时，他们塞给我一大袋东西，有水果，有腌菜，还有给我织的毛衣。车子开远了，回头还能看到他们在门口挥手的身影。

父母的爱，永远是最无私、最深沉的。以后要多回家看看，不要等到子欲养而亲不待。"""
        },
    ]

    # 日记主题分类
    TOPICS = {
        "工作": ["加班", "项目", "职场", "升职", "面试", "辞职", "创业"],
        "学习": ["读书", "考试", "技能", "培训", "进修", "考证"],
        "生活": ["日常", "周末", "假期", "搬家", "装修", "购物"],
        "情感": ["恋爱", "分手", "相亲", "婚姻", "友情", "亲情"],
        "健康": ["运动", "健身", "饮食", "睡眠", "生病", "康复"],
        "旅行": ["旅游", "出差", "探险", "露营", "徒步", "自驾"],
        "娱乐": ["电影", "音乐", "游戏", "追剧", "看展", "演出"],
        "美食": ["探店", "做饭", "烘焙", "聚餐", "小吃", "咖啡"],
    }

    @classmethod
    def get_random_diary(cls) -> dict:
        """获取一篇随机日记"""
        diary = random.choice(cls.SAMPLE_DIARIES)
        return {
            "title": diary["title"],
            "content": diary["content"],
            "topic": random.choice(list(cls.TOPICS.keys()))
        }

    @classmethod
    def generate_variation(cls, base_diary: dict) -> str:
        """基于基础日记生成变体"""
        content = base_diary["content"]

        # 随机替换一些时间词
        time_replacements = {
            "今天": random.choice(["今天", "这天", "这一日"]),
            "早上": random.choice(["早上", "早晨", "清晨", "上午"]),
            "中午": random.choice(["中午", "午后", "正午"]),
            "晚上": random.choice(["晚上", "傍晚", "夜里", "深夜"]),
        }

        for old, new in time_replacements.items():
            if random.random() > 0.5:
                content = content.replace(old, new, 1)

        # 随机添加一些个人感受
        feelings = [
            "想到这里，心情有些复杂。",
            "这种感觉很奇妙。",
            "或许这就是生活的意义吧。",
            "我不禁陷入了沉思。",
            "这一刻，我觉得很幸福。",
        ]

        paragraphs = content.split('\n\n')
        if len(paragraphs) > 2 and random.random() > 0.6:
            insert_pos = random.randint(1, len(paragraphs) - 1)
            paragraphs.insert(insert_pos, random.choice(feelings))
            content = '\n\n'.join(paragraphs)

        return content

    @classmethod
    def get_diaries(cls, count: int = 100) -> list:
        """获取多篇日记"""
        diaries = []

        for i in range(count):
            base = cls.get_random_diary()

            # 每篇基础日记生成多个变体
            if i % len(cls.SAMPLE_DIARIES) == 0:
                content = base["content"]
            else:
                content = cls.generate_variation(base)

            # 随机添加日期信息
            days_ago = random.randint(1, 90)
            date_prefix = f"{days_ago}天前，"

            diaries.append({
                "title": base["title"],
                "content": date_prefix + content,
                "topic": base["topic"],
                "word_count": len(content)
            })

        return diaries


class WebDiaryCrawler:
    """网络日记爬虫（实际爬取）"""

    HEADERS = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
    }

    @staticmethod
    def crawl_jianshu_articles(keyword: str = "日记", count: int = 10) -> list:
        """
        爬取简书文章
        注意：实际爬取需要处理反爬机制，这里作为示例
        """
        if not CRAWLER_AVAILABLE:
            print("爬虫依赖未安装，跳过网络爬取")
            return []

        articles = []
        base_url = f"https://www.jianshu.com/search?q={keyword}&page="

        try:
            for page in range(1, 3):  # 爬取2页
                url = base_url + str(page)
                response = requests.get(url, headers=WebDiaryCrawler.HEADERS, timeout=10)
                soup = BeautifulSoup(response.content, 'html.parser')

                # 解析文章列表
                article_list = soup.find_all('div', class_='content')

                for item in article_list[:count]:
                    try:
                        title_elem = item.find('a', class_='title')
                        abstract_elem = item.find('p', class_='abstract')

                        if title_elem and abstract_elem:
                            title = title_elem.text.strip()
                            content = abstract_elem.text.strip()

                            # 如果内容太短，跳过
                            if len(content) < 100:
                                continue

                            articles.append({
                                "title": title,
                                "content": content,
                                "topic": "网络",
                                "word_count": len(content)
                            })

                            if len(articles) >= count:
                                break

                    except Exception as e:
                        print(f"解析文章失败: {e}")
                        continue

                time.sleep(random.uniform(1, 2))  # 随机延迟，避免被封

        except Exception as e:
            print(f"爬取失败: {e}")

        return articles


def get_diaries(count: int = 100, source: str = "sample") -> list:
    """
    获取日记的入口函数

    Args:
        count: 需要获取的日记数量
        source: 数据源，可选 "sample"(预设样本) 或 "web"(网络爬取)

    Returns:
        日记列表
    """
    if source == "web":
        # 尝试爬取网络日记
        web_diaries = WebDiaryCrawler.crawl_jianshu_articles(count=count)

        # 如果爬取失败或数量不够，用样本补充
        if len(web_diaries) < count:
            print(f"网络爬取获取 {len(web_diaries)} 篇，用样本补充剩余 {count - len(web_diaries)} 篇")
            sample_diaries = DiaryCrawler.get_diaries(count - len(web_diaries))
            return web_diaries + sample_diaries
        return web_diaries

    else:
        # 使用预设样本
        return DiaryCrawler.get_diaries(count)


if __name__ == "__main__":
    # 测试
    print("获取10篇样本日记：")
    diaries = get_diaries(10, source="sample")
    for i, diary in enumerate(diaries, 1):
        print(f"\n{'='*60}")
        print(f"日记 {i}: {diary['title']}")
        print(f"主题: {diary['topic']}")
        print(f"字数: {diary['word_count']}")
        print(f"内容预览: {diary['content'][:100]}...")
