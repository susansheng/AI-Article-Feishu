# -*- coding: utf-8 -*-
"""
飞书文档写入脚本 - 第二篇：Claude Code
复用 feishu_write.py 的基础函数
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
            "一个研究预览工具，一年做到 25 亿美元年化收入，"
            "成为开发者工具史上增速最快的产品之一。"
            "但让 Anthropic 头疼的不是怎么赚更多，"
            "而是它每多赚一块钱，就离自己的 API 客户远一步。",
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
        ("AI 编码工具正从\"帮你补全\"变成\"替你干活\"。", "bold"),
        "Claude Code 是这个范式切换的标志性产品——"
        "它不是更好的自动补全，它是一个住在你终端里的程序员。",
    ),
    ordered_item(
        (
            "Anthropic 同时做平台（卖 API 给 Cursor）和做产品"
            "（用 Claude Code 抢 Cursor 的用户），是精明但危险的一步。",
            "bold",
        ),
        "苹果 App Store 的剧本，正在 AI 编码赛道重演。",
    ),
    ordered_item(
        (
            "这场博弈的终局不取决于谁的工具更好用，"
            "而取决于谁控制底层模型。",
            "bold",
        ),
        "控制模型的人，随时可以掀桌。",
    ),
    text_block(""),
    text_block("下面展开说。"),
]

batch2 = [
    divider(),
    h2("一年从 0 到 25 亿：它做对了什么"),
    text_block(""),
    text_block(
        "先说背景。Claude Code 是 Anthropic 在 2025 年 2 月推出的终端编码工具。"
        "和你用的 ChatGPT 写代码的区别：ChatGPT 只能在对话框里给你看代码，"
        "Claude Code 直接在你的电脑上读文件、写代码、跑测试、提交 Git。"
        "不是\"帮你写\"，是\"替你写完\"。",
    ),
    text_block(""),
    text_block(
        "一年做到 25 亿美元年化收入"
        "（占 Anthropic 总收入 140 亿的 18%），"
        "有三个关键决策值得拆解：",
    ),
    text_block(""),
    h3("第一步：选 CLI 不选 IDE——看似反直觉，实际是神来之笔"),
    text_block(""),
    text_block(
        "市面上的 AI 编码工具几乎都选了 IDE 路线："
        "Cursor 做了一个独立编辑器，GitHub Copilot 嵌入 VS Code，"
        "Windsurf 也做了自己的 IDE。"
        "Anthropic 反其道而行，做了一个终端命令行工具。",
    ),
    text_block(""),
    text_block(
        "为什么？因为 Cursor 和 Windsurf 都是 Anthropic 的 API 付费客户。"
        "做 IDE 等于直接向金主开战。"
        "CLI 是一个巧妙的侧翼进攻——"
        "看起来和 IDE 不在同一品类，但实际上蚕食同样的用户群。",
    ),
    text_block(""),
    text_block(
        (
            "做产品的人可以记住这个逻辑："
            "不跟客户正面撞，但悄悄包抄他们的用户。",
            "bold",
        )
    ),
    text_block(""),
    h3("第二步：用自家最强模型做护城河"),
    text_block(""),
    text_block(
        "Claude Code 默认使用 Claude 最新最强的模型。"
        "Cursor 用户用 Sonnet（中端），Claude Code 用户用 Opus（旗舰）。"
        "这不是技术差距，是供应链优势——"
        "你永远不可能在别人的平台上拿到和平台方一样的资源。",
    ),
    text_block(""),
    text_block(
        "SWE-bench（业界标准编码评测）得分从 2024 年的 50% 飙到 2025 年的 80%+。"
        "这个速度意味着 AI 编码不是在线性进步，"
        "而是在指数级逼近\"能独立完成真实开发任务\"的临界点。",
    ),
    text_block(""),
    h3("第三步：企业渗透——让 CTO 买单，不让程序员自费"),
    text_block(""),
    text_block(
        "Claude Code 快速补齐了 SSO、角色权限、管理员控制面板等企业功能。"
        "目标不是成为程序员的个人玩具，而是开发团队的标准基础设施。"
        "企业订阅已占收入一半以上。",
    ),
    text_block(""),
    text_block(
        (
            "我的判断：Claude Code 的增长不是意外，"
            "是三步精心设计的棋——"
            "用 CLI 避免正面冲突，用模型优势制造体验差距，"
            "用企业功能锁定付费能力最强的客户。",
            "bold",
        )
    ),
]

batch3 = [
    divider(),
    h2("既当裁判又下场"),
    text_block(""),
    text_block(("这是本文最核心的矛盾。", "bold")),
    text_block(""),
    text_block(
        "Anthropic 有两个身份。"
        "第一个：平台方。它把 Claude 模型通过 API 卖给 Cursor、Windsurf、GitHub Copilot。"
        "这些工具每调用一次 Claude，Anthropic 都赚钱。"
        "第二个：选手。它自己做 Claude Code，直接和这些客户抢同一批开发者。",
    ),
    text_block(""),
    text_block("这两个身份的冲突，在 2026 年 1 月集中爆发。"),
    text_block(""),
    text_block(
        ("1 月 9 日", "bold"),
        "，Anthropic 部署技术限制，阻止第三方工具使用 Claude Pro/Max 订阅。"
        "OpenCode——5.6 万 GitHub Star 的开源编码工具——一夜瘫痪。"
        "Cursor 用户也受波及。",
    ),
    text_block(""),
    text_block(
        ("1 月 22 日", "bold"),
        "，开发者 Hugo Daniel 因做了一个自动生成 Claude Code 配置文件的脚手架工具，"
        "被直接封号，退款 220 欧元，零解释。",
    ),
    text_block(""),
    text_block(
        "还有一个持续的怨言：Claude Code 的 token 消耗完全不透明。"
        "一个简单任务可能在后台消耗数万 token，"
        "有开发者形容\"账单像黑箱\"。"
        "更讽刺的是，当开发者在 Anthropic 的 Discord 频道抱怨速率限制时，"
        "批评言论被版主删除。",
    ),
    text_block(""),
    text_block(
        "本质是什么？",
        ("Anthropic 在用平台权力保护自己的产品。", "bold"),
        "它既制定规则（控制谁能用 Claude 模型），又在规则下参与竞争。"
        "和苹果一模一样——苹果既运营 App Store（制定规则、抽成 30%），"
        "又自己做 Apple Music 和开发者直接竞争。",
    ),
    text_block(""),
    text_block(
        "但区别在于：苹果有 iPhone 硬件锁定，"
        "开发者骂归骂，离不开 iOS 生态。",
        ("Anthropic 没有这个锁定力。", "bold"),
        "开发者可以随时切到 GPT、Gemini 或者开源模型。",
    ),
    text_block(""),
    text_block(
        (
            "这就是 Anthropic 的困局：想学苹果的玩法，"
            "但还没有苹果的锁定能力。动作太激进，开发者会用脚投票。",
            "bold",
        )
    ),
]

batch4 = [
    divider(),
    h2("控制模型的人可以掀桌"),
    text_block(""),
    text_block(("这是整篇文章最重要的判断。", "bold")),
    text_block(""),
    text_block("拉远视角，AI 编码赛道的底层结构是这样的："),
    text_block(""),
    text_block(("第一阵营——有模型的：", "bold")),
    bullet("Anthropic：Claude Code + Claude 模型"),
    bullet("OpenAI：Codex + GPT 模型"),
    bullet("Google：Gemini Code Assist + Gemini 模型"),
    text_block(""),
    text_block(("第二阵营——没模型的：", "bold")),
    bullet("Cursor：依赖 Claude/GPT API"),
    bullet("Windsurf：依赖 Claude/GPT API"),
    bullet("GitHub Copilot：背靠微软，但模型来自 OpenAI"),
    text_block(""),
    text_block(
        "第一阵营的共同点：同时控制模型和工具。"
        "它们可以给自己的工具优先用最强模型、在定价上让利、"
        "在技术层面限制竞争对手——Anthropic 已经这么做了。",
    ),
    text_block(""),
    text_block(
        "第二阵营的共同点：核心能力掌握在别人手里。"
        "Cursor 今天用 Claude 写出的代码很好，"
        "但如果明天 Anthropic 提价 50%，"
        "或者限制 Cursor 只能用中端模型呢？",
    ),
    text_block(""),
    text_block("历史上\"平台方下场做产品\"的结局高度一致："),
    text_block(""),
    bullet("微软做 Teams → Slack 增长预期崩塌，被 Salesforce 接盘"),
    bullet("Google 做 Chrome → Firefox 市场份额从 30% 跌到不足 3%"),
    bullet("苹果做 Apple Music → 第三方音乐 App 几乎全退出 iOS"),
    text_block(""),
    text_block(
        (
            "我的判断：没有自研模型的 AI 编码工具，窗口期只有两到三年。",
            "bold",
        ),
        "要么在窗口期内建立足够强的用户粘性和技术壁垒，"
        "要么被模型方边缘化。",
    ),
    text_block(""),
    text_block(
        "Cursor 目前的策略是\"多模型支持\"——"
        "同时接入 Claude、GPT、Gemini，不绑死一家。"
        "方向是对的，但不够。"
        "当每一家模型方都在做自己的编码工具时，"
        "\"多模型支持\"意味着你在多个平台方的战场上同时作战。",
    ),
]

batch5 = [
    divider(),
    h2("赛道格局：谁能活过洗牌期"),
    text_block(""),
    text_block("直接给判断："),
    text_block(""),
    text_block(
        ("GitHub Copilot", "bold"),
        " — 靠微软分发优势（VS Code + GitHub），市占率最高（约 42%）。"
        "但产品体验不是最好的，更像\"默认选项\"而不是\"最佳选项\"。"
        "微软不需要 Copilot 赚钱，它只需要用 Copilot 卖 Azure。",
    ),
    text_block(""),
    text_block(
        ("Cursor", "bold"),
        " — 目前体验最好的 AI IDE，开发者口碑最强。"
        "但没有自研模型，命脉在别人手里。"
        "我给它的独立运营窗口期判断是两年。"
        "它是最有可能被收购的标的——"
        "好 IDE + 忠诚用户群，对任何模型方都有吸引力。",
    ),
    text_block(""),
    text_block(
        ("Claude Code", "bold"),
        " — Anthropic 的亲儿子，模型优势明显，企业渗透加速。"
        "最大风险不是竞品，是\"伪开放\"策略引发开发者反弹。",
    ),
    text_block(""),
    text_block(
        ("OpenAI Codex", "bold"),
        " — 云端异步模式，和 Claude Code 本地即时执行形成差异化。"
        "推出时间晚，免费策略拉用户，但长期商业模式待验证。",
    ),
    text_block(""),
    text_block(
        ("Devin", "bold"),
        " — 全托管，\"把任务扔给远程队友\"。"
        "差异化最大，天花板也最明显——"
        "开发者不信任完全黑盒的代码生成。",
    ),
    text_block(""),
    text_block(
        ("我的判断：两年后这个赛道会收敛到两三家。", "bold"),
        "有模型的（Anthropic + OpenAI）占主导，"
        "没模型的要么找到垂直场景，要么被收购。",
    ),
]

batch6 = [
    divider(),
    h2("所以这跟你有什么关系"),
    text_block(""),
    text_block(("如果你是开发者：", "bold")),
    text_block(
        "现在值得同时试用 Claude Code 和 Cursor，"
        "体验\"代理式\"和\"IDE 式\"两种工作方式的差异。"
        "但不要把工作流完全绑死在一个工具上——"
        "这个赛道的变化速度意味着今天的赢家明天可能改规则。"
        "特别注意 token 消耗，Claude Code 的实际使用成本比订阅价格高得多。",
    ),
    text_block(""),
    text_block(("如果你做产品或创业：", "bold")),
    text_block(
        "纯工具层的机会窗口正在关闭。但有两个方向有空间：",
    ),
    bullet(
        ("垂直场景的 AI 编码", "bold"),
        "——不是通用编程，"
        "而是特定行业（金融、医疗、嵌入式）的代码生成，"
        "通用大模型在这些领域表现不够好",
    ),
    bullet(
        ("围绕 AI 编码的基础设施", "bold"),
        "——代码审查、安全扫描、测试生成，"
        "这些\"模型方不会做但企业必须有\"的环节",
    ),
    text_block(""),
    text_block(("如果你是投资人或分析师：", "bold")),
    text_block(
        "AI 编码赛道最大的 alpha 不在工具层，在模型层。"
        "评估 Cursor、Windsurf 这类公司时，"
        "核心问题不是\"产品好不好用\"，"
        "而是\"如果模型方断供或提价，它们还能活几年\"。"
        "关注谁在建立独立于模型的技术壁垒——那才是护城河。",
    ),
    text_block(""),
    divider(),
    h2("信息来源"),
    text_block(""),
    bullet("Anthropic — Claude Code 官方文档及产品页"),
    bullet("Anthropic — Claude Opus 4.6 发布公告"),
    bullet("Anthropic — Series G 融资公告（380 亿美元估值）"),
    bullet(
        "VentureBeat — Anthropic Cracks Down on Unauthorized Claude Usage "
        "by Third-Party Harnesses"
    ),
    bullet("ByteIota — Claude Code Banned Developer for Scaffolding"),
    bullet("The Register — Claude Devs Complain About Usage Limits"),
    bullet("WebProNews — Claude Code's Hidden Cost Problem"),
    bullet("Sacra — Anthropic Revenue and Valuation Data"),
    bullet("AI Tool Discovery — Claude Code Reddit Community Research"),
    bullet("Faros AI — Best AI Coding Agents 2026"),
    bullet("Builder.io — Devin vs Claude Code"),
    bullet("Northflank — Claude Code vs OpenAI Codex"),
]


# ============================================================
# 配图（8 张，遵循已验证的 prompt 规则）
# 规则：不画人脸/手指/密集小物体/具体建筑/需要逻辑正确的棋盘文字
#       主体大、少、焦点明确，线条干净，抽象几何体优先
# ============================================================
SECTION_IMAGES = {
    # ── batch1 题图：范式切换——终端光标辐射能量 ──
    "batch1": [
        {
            "prompt": (
                "a giant glowing command line cursor symbol blinking in the center "
                "of a dark void, six clean straight cyan laser beams radiating "
                "outward symmetrically from the cursor, "
                "the cursor emits a bright white core light, "
                "faint blue grid on the ground plane stretching to horizon, "
                "grand sense of scale, minimalist and powerful, "
                "sharp crisp lines, cinematic wide angle, "
                "dark navy background, octane render, "
                "no text, no watermark, no logo, 4k"
            ),
            "filename": "claude_code_hero.png",
            "label": "题图：终端里的新范式",
        },
    ],
    # ── batch2 增长拆解：CLI 概念 + 企业渗透 ──
    "batch2": [
        {
            "prompt": (
                "a sleek floating holographic terminal window in a dark room, "
                "glowing green and cyan code lines streaming upward from the screen "
                "like a calm fountain of light, "
                "the terminal has a thin metallic frame with soft rim lighting, "
                "dark reflective floor, shallow depth of field, "
                "clean composition, single focal point, "
                "moody sci-fi atmosphere, no clutter, "
                "no text, no watermark, 4k"
            ),
            "filename": "claude_code_terminal.png",
            "label": "CLI 终端概念图",
        },
        {
            "prompt": (
                "a large glowing blue shield emblem floating above "
                "a grid of small connected luminous nodes on a dark surface, "
                "the shield has a minimalist lock icon in its center, "
                "representing enterprise security and control, "
                "clean geometric design, soft volumetric light from the shield, "
                "dark background, cool blue and silver palette, "
                "grand and professional atmosphere, "
                "no text, no watermark, 4k"
            ),
            "filename": "claude_code_enterprise.png",
            "label": "企业渗透概念图",
        },
    ],
    # ── batch3 裁判下场：一个实体两个影子 ──
    "batch3": [
        {
            "prompt": (
                "a single tall luminous white monolith standing on a dark reflective floor, "
                "it casts two completely different shadows on opposite sides, "
                "the left shadow is shaped like an open bridge or platform, "
                "the right shadow is shaped like a closed fist or barrier, "
                "dramatic single spotlight from directly above, "
                "strong contrast, clean minimalist composition, "
                "conceptual art about duality of power, "
                "dark background, no human, no face, "
                "no text, no watermark, 4k"
            ),
            "filename": "claude_code_duality.png",
            "label": "平台与选手的双重身份",
        },
    ],
    # ── batch4 模型控制：底层金字塔 + 历史多米诺 ──
    "batch4": [
        {
            "prompt": (
                "a towering pyramid structure made of three distinct light layers, "
                "the bottom layer is the largest and brightest glowing deep blue "
                "representing the foundation, "
                "the middle layer is medium sized glowing cyan, "
                "the top layer is smallest glowing white, "
                "each layer clearly separated with sharp edges, "
                "the pyramid floats in a dark void with faint particles, "
                "dramatic upward perspective, sense of power hierarchy, "
                "clean geometric, no text, no watermark, 4k"
            ),
            "filename": "claude_code_pyramid.png",
            "label": "模型层控制一切",
        },
        {
            "prompt": (
                "a row of five standing dominoes on a dark reflective surface, "
                "the first domino is very large and glowing bright cyan, "
                "each subsequent domino is smaller and dimmer, "
                "the large domino is tilting forward about to topple the others, "
                "dramatic side lighting casting long shadows, "
                "sense of chain reaction and inevitability, "
                "clean minimalist composition, dark background, "
                "sharp rendering, no text, no watermark, 4k"
            ),
            "filename": "claude_code_domino.png",
            "label": "平台方下场的多米诺效应",
        },
    ],
    # ── batch5 赛道格局：五个几何体 ──
    "batch5": [
        {
            "prompt": (
                "five distinct glowing geometric shapes standing in a line "
                "on a dark reflective surface, "
                "from left to right: a cyan sphere, an orange cube, "
                "a white pyramid, an emerald diamond, and a crimson cylinder, "
                "each shape casts a colored reflection on the glossy black floor, "
                "dramatic rim lighting from behind, "
                "clean composition, sense of competition and comparison, "
                "dark background, cinematic wide shot, "
                "no text, no watermark, 4k"
            ),
            "filename": "claude_code_competition.png",
            "label": "五大玩家竞争格局",
        },
    ],
    # ── batch6 行动指引：分岔光路 ──
    "batch6": [
        {
            "prompt": (
                "a lone small silhouetted figure standing at a fork "
                "where a single glowing path splits into three diverging light roads, "
                "one road glows blue heading upward to the left, "
                "one road glows amber heading straight ahead, "
                "one road glows emerald heading upward to the right, "
                "vast dark landscape, epic sense of scale and solitude, "
                "atmospheric fog at ground level, "
                "backlit figure with subtle rim light, "
                "cinematic ultra wide panoramic, "
                "no text, no watermark, 4k"
            ),
            "filename": "claude_code_choice.png",
            "label": "行动抉择概念图",
        },
    ],
}


# ============================================================
# 执行写入
# ============================================================
if __name__ == "__main__":
    TOKEN = refresh_user_token()
    TITLE = "Claude Code 一年 25 亿，Anthropic 的「既当裁判又下场」困局"
    print(f"正在创建文档: {TITLE}")
    NODE_TOKEN, DOC_ID = create_wiki_document(TOKEN, TITLE)
    print(f"文档已创建: node={NODE_TOKEN}, doc={DOC_ID}")
    print(f"配图模式: {'跳过' if SKIP_IMAGE else '开启'}")
    print()

    all_sections = [
        ("batch1", batch1, "导语+结论"),
        ("batch2", batch2, "增长拆解"),
        ("batch3", batch3, "既当裁判又下场"),
        ("batch4", batch4, "控制模型的人可以掀桌"),
        ("batch5", batch5, "赛道格局"),
        ("batch6", batch6, "行动指引+来源"),
    ]

    total_images = sum(len(imgs) for imgs in SECTION_IMAGES.values())
    print(f"计划生成 {total_images} 张配图")

    # 第一阶段：生成所有图片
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

    # 第二阶段：写入文档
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
