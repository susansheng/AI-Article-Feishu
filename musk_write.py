# -*- coding: utf-8 -*-
"""
飞书文档写入脚本 - 第三篇：马斯克 AI 闭环帝国
"""
import sys
import time

from feishu_write import (
    refresh_user_token,
    create_wiki_document,
    send_blocks,
    insert_image_to_doc,
    generate_image,
    text_block,
    h2,
    h3,
    bullet,
    ordered_item,
    divider,
    IMAGES_DIR,
)

SKIP_IMAGE = "--no-image" in sys.argv


# ============================================================
# 文章内容
# ============================================================
batch1 = [
    text_block(
        (
            "SpaceX 以 1.25 万亿美元收购 xAI，完成史上最大企业并购。"
            "马斯克把火箭公司和 AI 公司合二为一，说要在太空建数据中心。"
            "听起来像科幻小说——但更值得关注的是这笔交易背后的逻辑："
            "一个每月烧 10 亿美元的 AI 公司，"
            "需要一个每年赚 80 亿的火箭公司来兜底。",
            "bold",
        )
    ),
    text_block(""),
    divider(),
    h2("先说结论"),
    text_block(""),
    text_block("这件事说明三个问题："),
    text_block(""),
    ordered_item(
        (
            "马斯克正在建的不是几家独立公司，而是一个闭环帝国。",
            "bold",
        ),
        "模型、数据、算力、硬件、人机接口，全部内循环。"
        "如果这个闭环跑通，他将拥有 AI 行业最深的护城河。",
    ),
    ordered_item(
        (
            "但这个帝国的每一次整合，都伴随着一次利益冲突。",
            "bold",
        ),
        "Tesla 的钱投 xAI，xAI 被 SpaceX 吞并，"
        "Tesla 股东被排除在新帝国之外。"
        "天才的系统工程和精心包装的利益输送，往往只有一线之隔。",
    ),
    ordered_item(
        (
            "最大的风险不是技术，不是竞争，是一个人的精力极限。",
            "bold",
        ),
        "DOGE 的\"有一点点成功\"、Optimus 的持续跳票、"
        "FSD 长达十年的\"明年实现\"——"
        "每一个都在提醒：注意力是不可复制的资源。",
    ),
    text_block(""),
    text_block("下面展开说。"),
]

batch2 = [
    divider(),
    h2("此人不需要介绍，但值得回顾"),
    text_block(""),
    text_block(
        "在拆解帝国之前，有必要快速回顾一下这个人做过什么。"
        "不是为了造神，是为了理解后面的分析需要一个什么量级的坐标系。"
    ),
    text_block(""),
    text_block(
        "12 岁，写了一款叫 Blastar 的太空游戏，卖了 500 美元。"
        "17 岁，独自离开南非，为了不去服兵役。"
    ),
    text_block(""),
    text_block(
        "2002 年，PayPal 以 15 亿美元被 eBay 收购，马斯克拿到 1.65 亿。"
        "大多数人拿到这笔钱会退休。"
        "他把几乎全部身家砸进了两家公司——1 亿给 SpaceX，7000 万给 Tesla。"
        "两家同时开，两家同时差点死掉。"
    ),
    text_block(""),
    text_block(
        "SpaceX 前三枚火箭全部爆炸。第四枚是最后的钱，炸了就破产。"
        "2008 年 9 月 28 日，猎鹰 1 号第四次发射，成功入轨。"
        "同一年，金融危机，Tesla 账上只剩几天的现金流。"
        "马斯克把最后的 3500 万美元私人存款全投进去，"
        "圣诞夜前一天完成融资，公司活了下来。"
    ),
    text_block(""),
    text_block(
        "后来的事情大家知道了。"
        "SpaceX 成为第一家把人送上国际空间站的私人公司。"
        "Tesla 成为全球市值最高的汽车公司。"
        "马斯克在 2021 年成为世界首富，目前身家约 7000 亿美元。"
    ),
    text_block(""),
    text_block(
        ("但真正让人觉得离谱的不是这些成就本身，是他同时在做的事情的数量。", "bold"),
        "此刻，他同时是 Tesla CEO、SpaceX CEO、xAI 创始人、"
        "X（Twitter）拥有者、Neuralink 联合创始人、Boring Company 创始人。"
        "六家公司，每一家都声称在颠覆一个行业。"
    ),
    text_block(""),
    text_block(
        "这是理解后面所有分析的前提：你需要接受一个事实——"
        "这个人确实做到过别人认为不可能的事，不止一次。"
        "但也正因如此，当他的版图扩张到一个人类认知的极限时，"
        "问题变得更值得追问。"
    ),
]

batch3 = [
    divider(),
    h2("1.25 万亿帝国的全景图"),
    text_block(""),
    text_block(
        "2026 年 2 月，SpaceX 以股票交换方式收购 xAI，"
        "合并后估值 1.25 万亿美元，成为有史以来最大的企业并购。"
        "马斯克的理由是\"2-3 年内太空将是 AI 算力成本最低的地方\"——"
        "要在轨道上建数据中心。"
    ),
    text_block(""),
    text_block(
        "但比这笔交易本身更重要的，"
        "是它让马斯克的帝国版图第一次显露出完整的闭环逻辑："
    ),
    text_block(""),
    bullet(
        ("xAI（模型层）", "bold"),
        "：Grok 模型，55.5 万块 NVIDIA GPU 的 Colossus 超算，每月烧 10 亿美元",
    ),
    bullet(
        ("X / Twitter（数据层）", "bold"),
        "：全球最大的实时公开对话数据源，直接喂给 Grok 训练",
    ),
    bullet(
        ("Tesla（硬件层）", "bold"),
        "：Optimus 人形机器人 + 全自动驾驶 + 全球最大的真实世界驾驶数据集",
    ),
    bullet(
        ("SpaceX（算力基础设施层）", "bold"),
        "：火箭发射能力 + 星链卫星网络 + 未来的轨道数据中心",
    ),
    bullet(
        ("Neuralink（人机接口层）", "bold"),
        "：脑机接口，已在多名患者身上成功植入",
    ),
    text_block(""),
    text_block(
        "每一环都在给其他环供给：X 的数据训练 Grok，"
        "Grok 的模型驱动 Optimus 和 FSD，"
        "Tesla 的真实世界数据反哺模型训练，"
        "SpaceX 提供算力和全球网络，"
        "Neuralink 探索终极的人机交互方式。"
    ),
    text_block(""),
    text_block(
        (
            "历史上没有人同时控制过 AI 产业链的这么多环节。",
            "bold",
        ),
        "Google 有模型和云，但没有机器人和火箭。"
        "OpenAI 有模型，但没有硬件和数据平台。"
        "苹果有芯片和设备，但 AI 能力一直是短板。"
    ),
    text_block(""),
    text_block(
        "如果这个闭环真的跑通——这是一个巨大的\"如果\"——"
        "马斯克将拥有 AI 行业最深的垂直整合护城河。"
    ),
    text_block(""),
    text_block("但\"如果\"之所以巨大，是因为接下来要说的两件事。"),
]

batch4 = [
    divider(),
    h2("每一次整合都是一次利益冲突"),
    text_block(""),
    text_block(("这是本文最核心的矛盾。", "bold")),
    text_block(""),
    text_block("先看一条资金流动链："),
    text_block(""),
    text_block(
        "Tesla 股东的钱 → Tesla 花 20 亿投资 xAI → "
        "xAI 被 SpaceX 收购 → SpaceX 计划 2026 年 IPO → "
        "马斯克（持 SpaceX 43% 股份）获益"
    ),
    text_block(""),
    text_block(
        "问题在哪？Tesla 股东投了 20 亿给 xAI，"
        "但 xAI 被 SpaceX 吞并后，这笔投资变成了 SpaceX 的资产。"
        "Tesla 股东被排除在马斯克新建的 1.25 万亿帝国之外——"
        "他们只持有 Tesla 的股票，不持有 SpaceX 的股票。"
    ),
    text_block(""),
    text_block("这不是唯一的利益冲突："),
    text_block(""),
    bullet(
        ("人才输送：", "bold"),
        "多名 Tesla AI 核心工程师被 xAI 挖走。"
        "Tesla 股东花钱培养的人才，在为马斯克的私人公司工作",
    ),
    bullet(
        ("技术归属：", "bold"),
        "xAI 告诉投资者，它将为 Tesla Optimus 构建 AI。"
        "这意味着 Optimus 最核心的软件价值可能不属于 Tesla，"
        "而属于已被 SpaceX 收购的 xAI",
    ),
    bullet(
        ("政治后果：", "bold"),
        "马斯克参与 DOGE，直接导致 Tesla 品牌受损——"
        "德国销量暴跌 48%，欧洲整体跌 28%。"
        "Tesla 股东承担品牌损失，但政治资本归马斯克个人",
    ),
    text_block(""),
    text_block(
        "美国参议员 Elizabeth Warren 已致信 Tesla 董事会，"
        "质疑马斯克违反信托义务。Tesla 股东也已提起诉讼。"
    ),
    text_block(""),
    text_block(
        (
            "我的判断：这个帝国的整合逻辑在商业上可能是天才的，"
            "但在公司治理上是灾难性的。",
            "bold",
        ),
        "当一个人同时控制六家公司，"
        "并且可以在它们之间自由调配资源时，"
        "\"协同效应\"和\"利益输送\"之间的界限，"
        "完全取决于这个人的自律——而不是制度的约束。"
    ),
]

batch5 = [
    divider(),
    h2("一个人的精力能撑起几个行业？"),
    text_block(""),
    text_block(("这是整篇文章最重要的判断。", "bold")),
    text_block(""),
    text_block("让我们看一下马斯克的承诺兑现记录："),
    text_block(""),
    text_block(
        ("FSD（全自动驾驶）", "bold"),
        "——从 2016 年起，马斯克几乎每年都说\"明年实现全自动驾驶\"。"
        "维基百科有一个专门页面记录他的预测列表。"
        "到 2026 年，FSD 仍然是一个需要驾驶员监督的辅助系统，"
        "连基本的 Robotaxi 监管文件都还没交齐。"
        "与此同时，Waymo 已经在多个城市运营真正的无人驾驶出租车。"
    ),
    text_block(""),
    text_block(
        ("Optimus（人形机器人）", "bold"),
        "——2025 年实际只生产了\"几百台\"，远低于宣称的 5000 台目标。"
        "设计负责人年中离职，导致生产暂停重新设计。"
        "但马斯克已经在说 2026 年产 10-30 万台，"
        "还在德州破土动工年产能 1000 万台的工厂。"
        "同时期，中国宇树科技的 G1 机器人已卖出 5500 台，定价仅 5900 美元。"
    ),
    text_block(""),
    text_block(
        ("DOGE（政府效率部）", "bold"),
        "——声称削减了 1500 亿美元政府支出，"
        "被共和党自己人承认是\"大规模夸大其词\"。"
        "2025 年 5 月，马斯克离开 DOGE，"
        "自评\"有一点点成功\"，并说如果重来不会再做。"
    ),
    text_block(""),
    text_block(
        ("你看到规律了吗？", "bold"),
        "每一个跳票和缩水，都发生在马斯克同时推进太多事情的时期。"
        "FSD 的进展在马斯克收购 Twitter 后明显放缓。"
        "Optimus 在马斯克参与 DOGE 期间陷入停滞。"
    ),
    text_block(""),
    text_block(
        "这不是能力问题——前面说了，"
        "这个人做到过很多别人做不到的事。这是物理问题。",
        ("一个人的注意力是有限的，不管这个人有多天才。", "bold"),
    ),
    text_block(""),
    text_block("而在马斯克忙于整合帝国的时候，竞争对手没有闲着："),
    text_block(""),
    bullet("BYD 在 2025 年超越 Tesla 成为全球最大电动车制造商"),
    bullet("Waymo 的无人驾驶出租车已在真实城市运营，Tesla 的 Robotaxi 还在测试"),
    bullet("宇树科技的人形机器人出货量已超过 Optimus 全年目标"),
    bullet("Tesla 欧洲销量暴跌——德国跌 48%，欧洲整体跌 28%"),
    text_block(""),
    text_block(
        (
            "我的判断：马斯克的闭环帝国在纸面上是完美的，"
            "但它有一个无法修补的单点故障——马斯克本人。",
            "bold",
        ),
        "如果他把精力集中在两三家公司上，每一家都可能改变世界。"
        "但同时推六家加一个政治项目，"
        "结果是每一家都在\"差一点\"的状态——"
        "差一点全自动驾驶，差一点量产机器人，差一点实现承诺。"
    ),
    text_block(""),
    divider(),
    h2("赛道格局：AI 闭环谁还在做"),
    text_block(""),
    text_block("直接给判断："),
    text_block(""),
    text_block(
        ("Google / Alphabet", "bold"),
        " — 最接近马斯克闭环程度的对手。"
        "有模型（Gemini）、有云（GCP）、有硬件（Pixel/TPU）、"
        "有自动驾驶（Waymo）、有数据（搜索+YouTube）。"
        "但 Google 的问题是组织惰性——它有所有的拼图，但拼不到一起。"
    ),
    text_block(""),
    text_block(
        ("苹果", "bold"),
        " — 有最强的芯片-设备闭环，但 AI 能力一直是短板。"
        "Apple Intelligence 被普遍认为落后于竞品。策略是等 AI 成熟后再整合。稳但慢。"
    ),
    text_block(""),
    text_block(
        ("中国方案", "bold"),
        " — 不是一个公司，而是一个生态。"
        "华为做芯片和模型，比亚迪做车和电池，宇树做机器人，百度做自动驾驶。"
        "没有一个人控制所有环节，但通过供应链和政策协同达到类似效果。"
        "劣势是缺乏统一的战略意志，优势是不存在\"单点故障\"。"
    ),
    text_block(""),
    text_block(
        ("我的判断：马斯克的路线是最激进的，也是风险最集中的。", "bold"),
        "Google 最安全但最慢。中国最分散但最有韧性。"
        "三年后回头看，真正决定胜负的不是谁的技术最强，"
        "而是谁的整合效率最高——同时还能活着。"
    ),
]

batch6 = [
    divider(),
    h2("所以这跟你有什么关系"),
    text_block(""),
    text_block(("如果你是开发者：", "bold")),
    text_block(
        "马斯克生态里目前对开发者最有价值的是 Grok API。"
        "Grok 在实时信息和长上下文（200 万 token）方面有独特优势，"
        "适合需要接入实时数据的应用场景。"
        "但 xAI 的 API 定价和稳定性仍在早期，别把核心业务绑死在上面。"
    ),
    text_block(""),
    text_block(("如果你做产品或创业：", "bold")),
    text_block(
        "马斯克的闭环逻辑有一个值得学习的核心思想：",
        ("让你的产品成为其他产品的数据来源和分发渠道。", "bold"),
        "X 的数据喂给 Grok，Grok 的能力增强 X 的产品体验，"
        "这个飞轮一旦转起来就很难被打破。"
        "但教训也很明确——不要让\"协同效应\"成为分散精力的借口。"
        "做好一件事比同时做六件事更有价值。"
    ),
    text_block(""),
    text_block(("如果你是投资人或分析师：", "bold")),
    text_block(
        "评估马斯克旗下公司时，核心问题不是\"这家公司技术好不好\"，"
        "而是\"马斯克的注意力现在在哪里\"。"
        "历史数据表明，他聚焦的公司就会突破，他分心的公司就会停滞。"
        "另外，Tesla-xAI-SpaceX 之间的资金和人才流动是一个必须持续监控的治理风险——"
        "这类风险在高速增长时被掩盖，在增速放缓时会集中爆发。"
    ),
    text_block(""),
    divider(),
    h2("信息来源"),
    text_block(""),
    bullet("CNBC — SpaceX-xAI Merger: Biggest Corporate Deal Ever"),
    bullet("TechCrunch — Elon Musk: SpaceX Acquires xAI, Data Centers in Space"),
    bullet("Electrek — SpaceX Bails Out xAI in Mega-Deal"),
    bullet("Invezz — xAI Secures $20B in Funding Amid Intensifying Scrutiny"),
    bullet("Sacra — xAI Revenue and Valuation Data"),
    bullet("Rest of World — China Humanoid Robots: Unitree, Agibot Lead Over Optimus"),
    bullet("Electrek — Tesla Invests $2 Billion in Elon Musk's xAI"),
    bullet("Electrek — xAI to Build AI for Tesla Optimus Amid Fiduciary Duty Lawsuit"),
    bullet("Seeking Alpha — Tesla Shareholders Not Invited to Musk's $1.25T Empire"),
    bullet("Elizabeth Warren — Letter to Tesla Board Re: Musk Conflicts of Interest"),
    bullet("CNN — Elon Musk Lasting Brand Damage to Tesla from DOGE"),
    bullet("NPR — 2025 Trump DOGE Musk Year-End Review"),
]


# ============================================================
# 配图（8 张）
# 规则：不画人脸/手指/密集小物体/具体建筑/棋盘
#       主体大、少、焦点明确，线条干净，抽象几何体优先
# ============================================================
SECTION_IMAGES = {
    # ── batch1 题图：帝国+火箭+AI融合 ──
    "batch1": [
        {
            "prompt": (
                "a massive dark monolith floating in outer space, "
                "half of its surface covered with glowing blue circuit patterns "
                "and the other half covered with metallic rocket thruster nozzles, "
                "a bright fusion of technology and space exploration, "
                "single object centered in frame, stars in background, "
                "dramatic rim lighting, grand and epic scale, "
                "clean composition, cinematic wide angle, "
                "no text, no watermark, no logo, 4k"
            ),
            "filename": "musk_hero.png",
            "label": "题图：AI与太空的融合",
        },
    ],
    # ── batch2 传奇简史：火箭发射+孤注一掷 ──
    "batch2": [
        {
            "prompt": (
                "a single rocket launching from a dark launchpad at night, "
                "brilliant orange exhaust flame illuminating the ground below, "
                "the rocket is small against a vast dark sky full of stars, "
                "long exposure light trail stretching upward, "
                "sense of solitude and determination, "
                "dramatic low angle perspective, cinematic, "
                "no text, no watermark, 4k"
            ),
            "filename": "musk_rocket.png",
            "label": "孤注一掷的发射",
        },
        {
            "prompt": (
                "six glowing orbs of different sizes and colors floating in a circle "
                "in dark space, connected by thin luminous threads forming a web, "
                "the largest orb is bright white at the top, others are cyan "
                "orange emerald amber and violet, "
                "representing an interconnected empire of companies, "
                "clean symmetrical layout, grand sense of scale, "
                "dark background, no text, no watermark, 4k"
            ),
            "filename": "musk_empire_orbs.png",
            "label": "六家公司的星图",
        },
    ],
    # ── batch3 闭环帝国：循环能量流 ──
    "batch3": [
        {
            "prompt": (
                "five glowing geometric nodes arranged in a perfect pentagon, "
                "bright energy streams flowing clockwise between each node "
                "forming a continuous loop, "
                "each node glows a distinct color blue cyan green amber white, "
                "the center of the pentagon has a bright convergence point, "
                "dark void background, clean sharp lines, "
                "sense of perpetual motion and self-sustaining system, "
                "cinematic, no text, no watermark, 4k"
            ),
            "filename": "musk_loop.png",
            "label": "闭环生态概念图",
        },
    ],
    # ── batch4 利益冲突：资金流向 ──
    "batch4": [
        {
            "prompt": (
                "three transparent glass containers of different sizes floating in darkness, "
                "glowing golden liquid flowing from the largest container "
                "through a thin tube into the medium container, "
                "then from the medium into the smallest, "
                "but nothing flowing back to the largest one, "
                "representing one-directional value transfer, "
                "dramatic spotlight from above, dark background, "
                "clean and conceptual, no text, no watermark, 4k"
            ),
            "filename": "musk_conflict.png",
            "label": "单向资金流动概念图",
        },
    ],
    # ── batch5 精力极限+赛道格局 ──
    "batch5": [
        {
            "prompt": (
                "a single bright white light source at the center "
                "with many thin beams trying to reach outward in all directions, "
                "but the beams fade and weaken the further they stretch, "
                "some beams barely flicker at their endpoints, "
                "representing limited energy spread too thin, "
                "dark background, melancholic and contemplative mood, "
                "clean minimalist composition, "
                "no text, no watermark, 4k"
            ),
            "filename": "musk_attention.png",
            "label": "精力分散概念图",
        },
        {
            "prompt": (
                "three distinct paths stretching into the distance on a dark plane, "
                "the left path is a single intense bright beam straight ahead, "
                "the center path splits into many weaker forking trails, "
                "the right path is a wide gentle glow spread across the surface, "
                "representing three different integration strategies, "
                "bird eye view perspective, dramatic lighting, "
                "clean and abstract, no text, no watermark, 4k"
            ),
            "filename": "musk_strategies.png",
            "label": "三种整合路线概念图",
        },
    ],
    # ── batch6 行动指引 ──
    "batch6": [
        {
            "prompt": (
                "a calm dark landscape with a single glowing compass floating "
                "above a reflective surface, the compass needle points upward "
                "emitting a soft golden beam into the starry sky, "
                "sense of guidance and contemplation, "
                "minimal elements, vast empty space around the compass, "
                "atmospheric fog at ground level, "
                "cinematic wide shot, no text, no watermark, 4k"
            ),
            "filename": "musk_guidance.png",
            "label": "行动指引概念图",
        },
    ],
}


# ============================================================
# 执行写入
# ============================================================
if __name__ == "__main__":
    TOKEN = refresh_user_token()
    TITLE = "马斯克的 AI 闭环帝国：一个人的精力能撑起几个颠覆性行业？"
    print(f"正在创建文档: {TITLE}")
    NODE_TOKEN, DOC_ID = create_wiki_document(TOKEN, TITLE)
    print(f"文档已创建: node={NODE_TOKEN}, doc={DOC_ID}")
    print(f"配图模式: {'跳过' if SKIP_IMAGE else '开启'}")
    print()

    all_sections = [
        ("batch1", batch1, "导语+结论"),
        ("batch2", batch2, "传奇简史"),
        ("batch3", batch3, "1.25万亿帝国全景图"),
        ("batch4", batch4, "利益冲突"),
        ("batch5", batch5, "精力极限+赛道格局"),
        ("batch6", batch6, "行动指引+来源"),
    ]

    total_images = sum(len(imgs) for imgs in SECTION_IMAGES.values())
    print(f"计划生成 {total_images} 张配图")

    image_paths = {}
    if not SKIP_IMAGE:
        print()
        print("=" * 50)
        print(f"第一阶段：生成 {total_images} 张配图")
        print("=" * 50)
        for key, img_list in SECTION_IMAGES.items():
            image_paths[key] = []
            for img_cfg in img_list:
                print(f"\n  生成: {img_cfg['label']}...")
                path = generate_image(
                    img_cfg["prompt"],
                    img_cfg["filename"],
                )
                if path:
                    image_paths[key].append(path)
                else:
                    print(f"    警告: {img_cfg['label']} 生成失败，跳过")

    print()
    print("=" * 50)
    print("第二阶段：写入飞书文档")
    print("=" * 50)

    inserted_count = 0
    for key, blocks, name in all_sections:
        print(f"\n  写入文本: {name} ({len(blocks)} 个 block)...")
        send_blocks(TOKEN, DOC_ID, blocks, name)
        time.sleep(0.5)

        if key in image_paths:
            img_list = SECTION_IMAGES.get(key, [])
            paths = image_paths[key]
            for i, path in enumerate(paths):
                label = img_list[i]["label"] if i < len(img_list) else f"配图{i+1}"
                print(f"  插入配图: {label}...")
                if insert_image_to_doc(TOKEN, DOC_ID, path, label):
                    inserted_count += 1
                time.sleep(0.3)

    print()
    print("=" * 50)
    print(f"全部完成！文档 ID: {DOC_ID}")
    print(f"共插入 {inserted_count}/{total_images} 张配图")
    print("请在飞书中打开文档查看")
