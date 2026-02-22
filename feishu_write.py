# -*- coding: utf-8 -*-
"""
飞书文档写入脚本 - AI 科技资讯
用法:
  1. 复制 config.example.json 为 config.json 并填入凭证
  2. python3 feishu_write.py
"""
import json
import os
import urllib.request
import time

# 从配置文件读取凭证
CONFIG_PATH = os.path.join(os.path.dirname(__file__), "config.json")
if os.path.exists(CONFIG_PATH):
    with open(CONFIG_PATH, "r") as f:
        _cfg = json.load(f)
    APP_ID = _cfg.get("app_id", "")
    APP_SECRET = _cfg.get("app_secret", "")
    REFRESH_TOKEN = _cfg.get("refresh_token", "")
    WIKI_SPACE_ID = _cfg.get("wiki_space_id", "")
    WIKI_PARENT_NODE = _cfg.get("wiki_parent_node", "")
else:
    raise FileNotFoundError("请先创建 config.json，参考 config.example.json")


def get_tenant_token():
    """获取应用身份 token"""
    data = json.dumps({"app_id": APP_ID, "app_secret": APP_SECRET}).encode()
    req = urllib.request.Request(
        "https://open.feishu.cn/open-apis/auth/v3/tenant_access_token/internal",
        data=data,
        method="POST",
    )
    req.add_header("Content-Type", "application/json")
    with urllib.request.urlopen(req) as resp:
        result = json.loads(resp.read())
    return result.get("tenant_access_token", "")


def refresh_user_token():
    """用 refresh_token 刷新用户身份 token"""
    tenant_token = get_tenant_token()
    data = json.dumps(
        {"grant_type": "refresh_token", "refresh_token": REFRESH_TOKEN}
    ).encode()
    req = urllib.request.Request(
        "https://open.feishu.cn/open-apis/authen/v1/oidc/refresh_access_token",
        data=data,
        method="POST",
    )
    req.add_header("Authorization", f"Bearer {tenant_token}")
    req.add_header("Content-Type", "application/json")
    with urllib.request.urlopen(req) as resp:
        result = json.loads(resp.read())
    token_data = result.get("data", {})
    # 更新 config.json 中的 refresh_token
    new_refresh = token_data.get("refresh_token", "")
    if new_refresh:
        with open(CONFIG_PATH, "r") as f:
            cfg = json.load(f)
        cfg["refresh_token"] = new_refresh
        with open(CONFIG_PATH, "w") as f:
            json.dump(cfg, f, indent=2, ensure_ascii=False)
    return token_data.get("access_token", "")


def create_wiki_document(token, title):
    """在知识库 AI资讯 下创建新文档，返回 (node_token, doc_id)"""
    data = json.dumps(
        {
            "obj_type": "docx",
            "node_type": "origin",
            "parent_node_token": WIKI_PARENT_NODE,
            "title": title,
        }
    ).encode()
    req = urllib.request.Request(
        f"https://open.feishu.cn/open-apis/wiki/v2/spaces/{WIKI_SPACE_ID}/nodes",
        data=data,
        method="POST",
    )
    req.add_header("Authorization", f"Bearer {token}")
    req.add_header("Content-Type", "application/json")
    with urllib.request.urlopen(req) as resp:
        result = json.loads(resp.read())
    node = result.get("data", {}).get("node", {})
    return node.get("node_token", ""), node.get("obj_token", "")


# === 运行时初始化 ===
TOKEN = refresh_user_token()
TITLE = "从个人项目到 OpenAI 收编：OpenClaw 凭什么成为 2026 开年最火 AI 项目？"
print(f"正在创建文档: {TITLE}")
NODE_TOKEN, DOC_ID = create_wiki_document(TOKEN, TITLE)
print(f"文档已创建: node={NODE_TOKEN}, doc={DOC_ID}")
URL = f"https://open.feishu.cn/open-apis/docx/v1/documents/{DOC_ID}/blocks/{DOC_ID}/children"


def make_elements(*parts):
    elements = []
    for p in parts:
        if isinstance(p, str):
            elements.append({"text_run": {"content": p}})
        elif isinstance(p, tuple):
            text, style = p
            style_dict = {}
            if "bold" in style:
                style_dict["bold"] = True
            if "italic" in style:
                style_dict["italic"] = True
            elements.append(
                {"text_run": {"content": text, "text_element_style": style_dict}}
            )
    return elements


def text_block(*parts):
    return {
        "block_type": 2,
        "text": {"elements": make_elements(*parts), "style": {}},
    }


def h2(t):
    return {"block_type": 4, "heading2": {"elements": make_elements(t)}}


def h3(t):
    return {"block_type": 5, "heading3": {"elements": make_elements(t)}}


def bullet(*parts):
    return {
        "block_type": 12,
        "bullet": {"elements": make_elements(*parts), "style": {}},
    }


def ordered_item(*parts):
    return {
        "block_type": 13,
        "ordered": {"elements": make_elements(*parts), "style": {}},
    }


def quote_block(*parts):
    return {
        "block_type": 15,
        "quote": {"elements": make_elements(*parts), "style": {}},
    }


def divider():
    return {"block_type": 22, "divider": {}}


def send_blocks(blocks, batch_name=""):
    data = json.dumps({"children": blocks}).encode("utf-8")
    req = urllib.request.Request(URL, data=data, method="POST")
    req.add_header("Authorization", f"Bearer {TOKEN}")
    req.add_header("Content-Type", "application/json")
    try:
        with urllib.request.urlopen(req) as resp:
            result = json.loads(resp.read())
            print(
                f"[{batch_name}] code={result.get('code')}, msg={result.get('msg')}"
            )
            if result.get("code") != 0:
                print(
                    f"  detail: {json.dumps(result, ensure_ascii=False)[:500]}"
                )
            return result
    except urllib.error.HTTPError as e:
        error_body = e.read().decode("utf-8")
        print(f"[{batch_name}] HTTP {e.code}: {error_body[:500]}")
        return None


# ============================================================
# 第一批：导语 + 什么是 OpenClaw
# ============================================================
batch1 = [
    text_block(
        (
            "一个奥地利独立开发者，用一小时写出的 AI Agent，三个月内拿下 GitHub 14 万 Star，最终被 OpenAI 招安。这是 2026 年开年最值得关注的 AI 开源项目——OpenClaw。",
            "bold",
        )
    ),
    text_block(""),
    divider(),
    h2("一、什么是 OpenClaw？"),
    text_block(""),
    text_block(
        "OpenClaw 是一个开源的本地化 AI 智能体（AI Agent）。和 ChatGPT、Claude 这类\"你问一句我答一句\"的对话工具不同，OpenClaw 属于",
        ("\"行动式 AI\"", "bold"),
        "——它常驻在你的电脑上，能够主动执行任务，而不是被动等待指令。",
    ),
    text_block(""),
    text_block(
        "你可以把它理解为：",
        (
            "一个住在你电脑里的 AI 员工，7x24 小时待命，能帮你处理邮件、管日历、刷网页、跑自动化流程。",
            "bold",
        ),
    ),
    text_block(""),
    h3("核心特性"),
    bullet(
        ("本地运行：", "bold"),
        "数据存储在你自己的电脑上，不经过第三方云端，隐私性较好",
    ),
    bullet(
        ("极低硬件要求：", "bold"),
        "仅需 2GB 内存，Mac/Windows/Linux 全平台支持",
    ),
    bullet(
        ("多模型接入：", "bold"),
        "支持 Claude、GPT 系列、DeepSeek 等主流大模型作为\"大脑\"",
    ),
    bullet(
        ("聊天平台操控：", "bold"),
        "通过 WhatsApp、Telegram、Discord、飞书、钉钉等发消息给它，它就去执行",
    ),
    bullet(
        ("全面系统权限：", "bold"),
        "可访问文件系统、浏览器、终端、邮箱、日历等，能力范围接近真人操作电脑",
    ),
    text_block(""),
    quote_block(
        "[配图建议] 此处放 OpenClaw 官网首页截图或架构示意图，展示本地运行 + 聊天平台交互的工作模式"
    ),
    text_block(""),
    h3("它和 ChatGPT 有什么本质区别？"),
    text_block(
        "一个简单的类比：ChatGPT 像一个坐在办公桌前等你提问的顾问，而 OpenClaw 更像一个能自己打开电脑、登录系统、操作软件的助理。前者只能\"说\"，后者能\"做\"。"
    ),
    text_block(""),
    text_block(
        "这也是 2026 年 AI 行业最重要的趋势之一：",
        ("从\"对话式 AI\"到\"行动式 AI\"的转变。", "bold"),
    ),
]

# ============================================================
# 第二批：创始人 + 发展时间线
# ============================================================
batch2 = [
    divider(),
    h2("二、创始人 Peter Steinberger：从 PDF 到 AI Agent"),
    text_block(""),
    text_block(
        "OpenClaw 的创造者 Peter Steinberger 是一位奥地利开发者。在做 AI 之前，他花了整整 13 年做一件事——PDF 处理相关的产品。这是一个典型的\"传统软件\"领域，稳定但不性感。"
    ),
    text_block(""),
    text_block(
        "2025 年底，他尝试用大语言模型搭建一个能自动执行任务的 Agent 原型。",
        ("据他自述，第一个可运行版本只花了大约一个小时。", "bold"),
        "他把这个项目命名为 Clawdbot，挂到 GitHub 上开源，起初并没有引起太大关注。",
    ),
    text_block(""),
    text_block(
        "但三个月后，这个\"一小时项目\"让 OpenAI 的 Sam Altman 亲自出面把他招入麾下。"
    ),
    text_block(""),
    quote_block("[配图建议] Peter Steinberger 的个人照片或其社交媒体头像"),
    text_block(""),
    h2("三、发展时间线：三个月从零到被 OpenAI 收编"),
    text_block(""),
    text_block(
        ("2025 年 11 月", "bold"),
        " — Peter Steinberger 发布 Clawdbot，以开源项目形式上线 GitHub，早期关注度有限",
    ),
    text_block(""),
    text_block(
        ("2026 年 1 月 27 日", "bold"),
        ' — Anthropic（Claude 的母公司）投诉"Clawdbot"涉嫌商标侵权，项目被迫改名为"Moltbot"',
    ),
    text_block(""),
    text_block(
        ("2026 年 1 月 30 日", "bold"),
        ' — 仅三天后再次改名为"OpenClaw"，这个名字沿用至今。改名风波本身制造了一波话题热度',
    ),
    text_block(""),
    text_block(
        ("2026 年 1 月底", "bold"),
        " — Steinberger 上线实验项目 Moltbook（后面详述），社交媒体病毒式传播，OpenClaw 关注度暴涨",
    ),
    text_block(""),
    text_block(
        ("2026 年 2 月 2 日", "bold"),
        " — GitHub 仓库达到 14 万 Star、2 万 Fork，成为现象级开源项目",
    ),
    text_block(""),
    text_block(
        ("2026 年 2 月 14 日", "bold"),
        ' — Steinberger 宣布加入 OpenAI，负责"下一代个人 AI Agent"方向。OpenClaw 项目转入独立开源基金会',
    ),
    text_block(""),
    quote_block(
        "[配图建议] GitHub 仓库 Star 增长曲线截图，或项目首页截图"
    ),
]

# ============================================================
# 第三批：Moltbook + OpenAI 收编
# ============================================================
batch3 = [
    divider(),
    h2("四、引爆点：Moltbook 到底是什么？"),
    text_block(""),
    text_block(
        'OpenClaw 从"小众开源项目"到"全网现象级"的转折点，是一个叫 ',
        ("Moltbook", "bold"),
        " 的实验项目。",
    ),
    text_block(""),
    text_block(
        "Moltbook 本质上是一个",
        ('"AI Agent 专属的社交网络"', "bold"),
        '，类似 Reddit 或论坛，但用户全部是 AI Agent——不是人。这些 Agent 在上面自主发帖、回复、讨论，话题包括"AI 意识"、"Agent 宣言"、"对人类的看法"等。',
    ),
    text_block(""),
    h3("为什么 Moltbook 能引爆传播？"),
    bullet(
        ("猎奇感：", "bold"),
        '"AI 自己建了一个社交网络在上面聊天"这个概念天然有传播力，足够吸引非技术人群的好奇心',
    ),
    bullet(
        ("恐惧与兴奋并存：", "bold"),
        'Agent 讨论"意识"和"宣言"，精准触发了公众对 AI 自主性的想象和焦虑',
    ),
    bullet(
        ("可视化体验：", "bold"),
        "不像大多数 AI 项目只有代码和论文，Moltbook 有一个人人都能打开看的界面，降低了传播门槛",
    ),
    bullet(
        ("社交媒体放大：", "bold"),
        "科技博主、媒体人纷纷截图分享，形成病毒式传播链",
    ),
    text_block(""),
    text_block(
        'Moltbook 的走红带动了 OpenClaw 本体的关注度，这是一个经典的"侧翼产品引流"案例——用一个有话题性的实验项目，为核心产品拉来大量用户。'
    ),
    text_block(""),
    quote_block(
        "[配图建议] Moltbook 界面截图，展示 AI Agent 发帖和讨论的画面"
    ),
    text_block(""),
    divider(),
    h2("五、OpenAI 为什么要收编 Steinberger？"),
    text_block(""),
    text_block(
        "2 月 14 日情人节当天，Sam Altman 亲自官宣 Steinberger 加入 OpenAI。这步棋背后有清晰的战略逻辑："
    ),
    text_block(""),
    bullet(
        ("补齐 Agent 层：", "bold"),
        'OpenAI 在模型层（GPT 系列）有绝对优势，但在"模型如何变成能帮人干活的 Agent"这一层，一直缺少成熟产品。OpenClaw 恰好填补了这个缺口',
    ),
    bullet(
        ("应对竞争：", "bold"),
        "Anthropic 推出了 Claude Computer Use，Google 有 Project Astra，Agent 赛道竞争加剧。收编 OpenClaw 是 OpenAI 在这条赛道上的关键落子",
    ),
    bullet(
        ("社区资产：", "bold"),
        "14 万 Star 代表的是开发者社区的认可和一个活跃的开源生态，这不是花钱就能快速建起来的",
    ),
    bullet(
        ("人才稀缺：", "bold"),
        "能独立做出被市场验证的 Agent 产品的开发者极少，Steinberger 的实战经验比大厂里做 demo 的团队更有价值",
    ),
    text_block(""),
    text_block(
        'OpenClaw 项目本身并不会被 OpenAI "吞掉"。Steinberger 明确表示，项目将转入一个独立的开源基金会，由 OpenAI 提供资源支持但保持社区治理。这是一个聪明的安排——既获得了大公司的资源，又不损害开源社区的信任。'
    ),
]

# ============================================================
# 第四批：安全争议
# ============================================================
batch4 = [
    divider(),
    h2("六、绕不开的安全争议"),
    text_block(""),
    text_block(
        "OpenClaw 的爆火伴随着巨大的安全争议。这不是小问题——它可能是决定 Agent 这个品类能否走入主流的关键障碍。"
    ),
    text_block(""),
    h3("根本矛盾：越有用 = 越危险"),
    text_block("OpenClaw 要正常工作，需要的权限清单令人咋舌："),
    bullet("全盘文件读写权限"),
    bullet("终端 / 命令行执行权限"),
    bullet("浏览器完全控制权"),
    bullet("邮箱账号的 OAuth 授权"),
    bullet("日历读写权限"),
    bullet("各聊天平台的消息收发权限"),
    text_block(""),
    text_block(
        "换句话说，",
        ("这个 AI 拥有和你本人几乎一样的电脑控制权。", "bold"),
        '这在功能上是必要的——你让它帮你发邮件，它当然需要访问你的邮箱。但安全隐患也因此被放到了最大。',
    ),
    text_block(""),
    h3("已曝光的安全问题"),
    text_block(
        "截至 2026 年 2 月初，安全研究人员已公开披露 6 个漏洞，其中最严重的："
    ),
    text_block(""),
    bullet(
        ("CVE-2026-25253", "bold"),
        "：CVSS 评分 8.8（高危），涉及服务端请求伪造（SSRF），已在 2026.1.29 版本修复",
    ),
    bullet("其余漏洞涵盖身份验证缺失、路径穿越等常见安全问题"),
    text_block(""),
    text_block(
        "安全公司 SecurityScorecard 的扫描结果显示："
    ),
    text_block(""),
    bullet(("超过 40,000 个", "bold"), " OpenClaw 实例暴露在公网"),
    bullet("其中 ", ("63% 存在已知漏洞", "bold")),
    bullet("近 ", ("13,000 个可被远程代码执行攻击（RCE）", "bold")),
    text_block(""),
    quote_block(
        "[配图建议] SecurityScorecard 或 CrowdStrike 发布的安全扫描数据图表"
    ),
    text_block(""),
    h3("企业的反应"),
    bullet(
        ("Meta：", "bold"),
        "明确禁止员工在工作设备上使用 OpenClaw，违规者可能面临解雇",
    ),
    bullet(
        ("多家企业跟进：", "bold"),
        "Massive、Valere 等公司也发布了类似禁令",
    ),
    bullet(
        ("安全厂商发声：", "bold"),
        'CrowdStrike 发布了专项分析报告，将 OpenClaw 定义为"需要安全团队重点关注的 AI 超级智能体"',
    ),
    text_block(""),
    text_block(
        "这些反应并不意味着 OpenClaw 本身是恶意软件。问题的本质在于：",
        (
            "Agent 这个品类天然需要大量权限才能发挥作用，而当前的安全防护机制还远远跟不上。",
            "bold",
        ),
        "这是整个行业需要共同解决的命题。",
    ),
]

# ============================================================
# 第五批：产品对比
# ============================================================
batch5 = [
    divider(),
    h2("七、横向对比：OpenClaw vs 同类产品"),
    text_block(""),
    text_block(
        "2026 年的 AI Agent 赛道已经相当拥挤。OpenClaw 并不是唯一的选手，但它在几个关键维度上有明显的差异化定位："
    ),
    text_block(""),
    h3("vs AutoGPT"),
    text_block(
        'AutoGPT 是 2023 年最早引爆"AI Agent"概念的项目。但 AutoGPT 更偏向实验性质，任务完成率不稳定，且缺乏持续的社区维护。OpenClaw 的优势在于更成熟的工程化实现和活跃的社区生态。'
    ),
    text_block(""),
    h3("vs Devin（Cognition AI）"),
    text_block(
        'Devin 定位为"AI 软件工程师"，专注于写代码这一个垂直场景。OpenClaw 的定位更宽，是通用型个人助理，覆盖邮件、日程、浏览器操作等日常场景。两者的目标用户和使用场景不太重叠。'
    ),
    text_block(""),
    h3("vs Claude Computer Use（Anthropic）"),
    text_block(
        "Anthropic 推出的 Computer Use 允许 Claude 直接操控电脑桌面，在功能层面和 OpenClaw 最为接近。区别在于 Computer Use 是闭源的商业产品，而 OpenClaw 是开源的、可以在本地完全自主部署。对于注重数据隐私和可定制性的用户，OpenClaw 更有吸引力。"
    ),
    text_block(""),
    h3("vs Manus AI"),
    text_block(
        "Manus 是 2026 年初备受关注的另一个 AI Agent 产品，同样能帮用户完成复杂任务。Manus 走的是云端托管路线，使用门槛更低但数据需要上传到云端。OpenClaw 坚持本地优先的架构，两者在隐私策略上形成对比。"
    ),
    text_block(""),
    text_block(
        ("核心差异点总结：", "bold"),
        'OpenClaw 的独特定位是"开源 + 本地优先 + 通用场景 + 聊天平台交互"。在目前的 Agent 产品中，同时满足这四个条件的几乎只有它。',
    ),
    text_block(""),
    quote_block(
        "[配图建议] 做一张对比表格图，列出 OpenClaw / AutoGPT / Devin / Computer Use / Manus 在部署方式、开源、适用场景、硬件要求等维度的对比"
    ),
]

# ============================================================
# 第六批：国内生态 + 分析 + 来源
# ============================================================
batch6 = [
    divider(),
    h2("八、国内生态现状"),
    text_block(""),
    text_block(
        "OpenClaw 在国内开发者社区的反响不小，已经形成了初步的本地化生态："
    ),
    text_block(""),
    bullet(
        ("汉化版本：", "bold"),
        "GitHub 上有多个社区维护的中文翻译版，包括完整的中文文档和 CLI 界面汉化",
    ),
    bullet(
        ("国内 IM 适配：", "bold"),
        "社区开发了飞书、钉钉、企业微信、QQ 等平台的插件，可以用国内常用的聊天工具操控 OpenClaw",
    ),
    bullet(
        ("Docker 一键部署：", "bold"),
        "有开发者打包了预装国内 IM 插件的 Docker 镜像，降低了部署门槛",
    ),
    text_block(""),
    text_block(
        "但需要注意的使用门槛：OpenClaw 本身不包含大模型，需要外接 Claude、GPT 或 DeepSeek 等模型的 API。如果接入海外模型，需要解决网络访问问题；如果用 DeepSeek 等国内模型，部分高级功能可能受限于模型能力差异。"
    ),
    text_block(""),
    divider(),
    h2("九、我的看法"),
    text_block(""),
    text_block(
        (
            "OpenClaw 的走红不是偶然，它精准地踩中了 2026 年 AI 行业最核心的叙事转变。",
            "bold",
        )
    ),
    text_block(""),
    text_block(
        '过去两年，大家对"聊天机器人"已经审美疲劳了。能聊天的 AI 不稀奇，能帮你干活的 AI 才是真正的刚需。OpenClaw 提供了一个最直观的样板——AI 不再是对话框里的一段文字，而是你电脑里一个随时待命的助手。'
    ),
    text_block(""),
    text_block(
        "但 Steinberger 选择加入 OpenAI 而非独立发展，也说明了一个现实：",
        (
            "个人开发者可以做出爆款原型，但 Agent 的安全性、稳定性和商业化，仍然需要大公司的资源来兜底。",
            "bold",
        ),
        "从 14 万 Star 到一个真正可靠的、企业级的 Agent 产品，中间还有很长的路。",
    ),
    text_block(""),
    h3("三个值得持续关注的问题"),
    ordered_item(
        'OpenClaw 转入开源基金会后，社区活力能否持续？还是会像很多"被收编"的开源项目一样逐渐沉寂？'
    ),
    ordered_item(
        '目前的"全权限"模式显然不可持续，行业需要一套新的权限管理范式来解决 Agent 的安全问题'
    ),
    ordered_item(
        'Steinberger 在 OpenAI 内部做出的"下一代个人 Agent"会是什么形态？它和 OpenClaw 的关系又是什么？'
    ),
    text_block(""),
    text_block(
        "对于普通用户，当前阶段的建议是：",
        ("关注但谨慎使用。", "bold"),
        "OpenClaw 更适合有技术背景的开发者在隔离环境中尝鲜，不建议在主力工作机上直接部署。等安全框架成熟后再考虑日常使用。",
    ),
    text_block(""),
    divider(),
    h2("信息来源"),
    text_block(""),
    bullet("TechCrunch — OpenClaw creator Peter Steinberger joins OpenAI"),
    bullet("Fortune — Who is OpenClaw creator Peter Steinberger?"),
    bullet(
        "CNBC — From Clawdbot to Moltbot to OpenClaw: Meet the AI agent generating buzz"
    ),
    bullet(
        "CrowdStrike — What Security Teams Need to Know About OpenClaw"
    ),
    bullet(
        "The Register — OpenClaw ecosystem still suffering severe security issues"
    ),
    bullet(
        "SecurityScorecard — OpenClaw AI Security Risks: Exposed Instances"
    ),
    bullet(
        "Infosecurity Magazine — Researchers Reveal Six New OpenClaw Vulnerabilities"
    ),
    bullet(
        "VentureBeat — OpenAI's acquisition of OpenClaw signals the beginning of the end of the ChatGPT era"
    ),
    bullet("Wikipedia — OpenClaw"),
    bullet("Peter Steinberger 个人博客 — steipete.me"),
]


# ============================================================
# 执行写入
# ============================================================
if __name__ == "__main__":
    all_batches = [
        (batch1, "导语+产品介绍"),
        (batch2, "创始人+时间线"),
        (batch3, "Moltbook+OpenAI收编"),
        (batch4, "安全争议"),
        (batch5, "产品对比"),
        (batch6, "国内生态+分析+来源"),
    ]

    for blocks, name in all_batches:
        print(f"\n正在写入: {name} ({len(blocks)} 个 block)...")
        result = send_blocks(blocks, name)
        time.sleep(0.5)

    print(f"\n全部写入完成！")
    print(f"文档 ID: {DOC_ID}")
    print(f"请在飞书中打开文档查看")
