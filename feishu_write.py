# -*- coding: utf-8 -*-
"""
飞书文档写入脚本 - AI 科技资讯
支持文本 + 自动生成配图（liblib API）

用法:
  1. 复制 config.example.json 为 config.json 并填入凭证
  2. python3 feishu_write.py
  3. 加 --no-image 跳过配图生成（纯文本模式）
"""
import hashlib
import hmac
import base64
import json
import mimetypes
import os
import sys
import time
import uuid
import urllib.request
import urllib.parse

# ============================================================
# 配置读取
# ============================================================
CONFIG_PATH = os.path.join(os.path.dirname(__file__), "config.json")
if os.path.exists(CONFIG_PATH):
    with open(CONFIG_PATH, "r") as f:
        _cfg = json.load(f)
    APP_ID = _cfg.get("app_id", "")
    APP_SECRET = _cfg.get("app_secret", "")
    REFRESH_TOKEN = _cfg.get("refresh_token", "")
    WIKI_SPACE_ID = _cfg.get("wiki_space_id", "")
    WIKI_PARENT_NODE = _cfg.get("wiki_parent_node", "")
    LIBLIB_AK = _cfg.get("liblib_access_key", "")
    LIBLIB_SK = _cfg.get("liblib_secret_key", "")
else:
    raise FileNotFoundError("请先创建 config.json，参考 config.example.json")

IMAGES_DIR = os.path.join(os.path.dirname(__file__), "images")
os.makedirs(IMAGES_DIR, exist_ok=True)

SKIP_IMAGE = "--no-image" in sys.argv


# ============================================================
# 飞书 API 基础函数
# ============================================================
def get_tenant_token():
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
    new_refresh = token_data.get("refresh_token", "")
    if new_refresh:
        with open(CONFIG_PATH, "r") as f:
            cfg = json.load(f)
        cfg["refresh_token"] = new_refresh
        with open(CONFIG_PATH, "w") as f:
            json.dump(cfg, f, indent=2, ensure_ascii=False)
    return token_data.get("access_token", "")


def create_wiki_document(token, title):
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


# ============================================================
# 飞书 Block 工具函数
# ============================================================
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
    return {"block_type": 2, "text": {"elements": make_elements(*parts), "style": {}}}


def h2(t):
    return {"block_type": 4, "heading2": {"elements": make_elements(t)}}


def h3(t):
    return {"block_type": 5, "heading3": {"elements": make_elements(t)}}


def bullet(*parts):
    return {"block_type": 12, "bullet": {"elements": make_elements(*parts), "style": {}}}


def ordered_item(*parts):
    return {"block_type": 13, "ordered": {"elements": make_elements(*parts), "style": {}}}


def quote_block(*parts):
    return {"block_type": 15, "quote": {"elements": make_elements(*parts), "style": {}}}


def divider():
    return {"block_type": 22, "divider": {}}


def send_blocks(token, doc_id, blocks, batch_name=""):
    url = f"https://open.feishu.cn/open-apis/docx/v1/documents/{doc_id}/blocks/{doc_id}/children"
    data = json.dumps({"children": blocks}).encode("utf-8")
    req = urllib.request.Request(url, data=data, method="POST")
    req.add_header("Authorization", f"Bearer {token}")
    req.add_header("Content-Type", "application/json")
    try:
        with urllib.request.urlopen(req) as resp:
            result = json.loads(resp.read())
            print(f"  [{batch_name}] code={result.get('code')}, msg={result.get('msg')}")
            if result.get("code") != 0:
                print(f"    detail: {json.dumps(result, ensure_ascii=False)[:500]}")
            return result
    except urllib.error.HTTPError as e:
        error_body = e.read().decode("utf-8")
        print(f"  [{batch_name}] HTTP {e.code}: {error_body[:500]}")
        return None


# ============================================================
# 飞书图片插入（三步：创建空block → 上传 → PATCH）
# ============================================================
def insert_image_to_doc(token, doc_id, image_path, label=""):
    """将本地图片插入飞书文档末尾，返回是否成功"""
    # 第一步：创建空图片 block
    url = f"https://open.feishu.cn/open-apis/docx/v1/documents/{doc_id}/blocks/{doc_id}/children"
    block = {"block_type": 27, "image": {}}
    data = json.dumps({"children": [block]}).encode("utf-8")
    req = urllib.request.Request(url, data=data, method="POST")
    req.add_header("Authorization", f"Bearer {token}")
    req.add_header("Content-Type", "application/json")
    try:
        with urllib.request.urlopen(req) as resp:
            result = json.loads(resp.read())
        if result.get("code") != 0:
            print(f"    [图片-创建block] 失败: {result.get('msg')}")
            return False
        children = result.get("data", {}).get("children", [])
        image_block_id = children[0].get("block_id", "") if children else ""
    except Exception as e:
        print(f"    [图片-创建block] 异常: {e}")
        return False

    # 第二步：上传图片到 block
    file_name = os.path.basename(image_path)
    file_size = os.path.getsize(image_path)
    mime_type = mimetypes.guess_type(image_path)[0] or "image/png"
    with open(image_path, "rb") as f:
        file_data = f.read()

    boundary = "----FormBoundary7MA4YWxkTrZu0gW"
    body_parts = []
    for field, value in [
        ("file_name", file_name),
        ("parent_type", "docx_image"),
        ("parent_node", image_block_id),
        ("size", str(file_size)),
    ]:
        body_parts.append(
            f"--{boundary}\r\n"
            f'Content-Disposition: form-data; name="{field}"\r\n\r\n'
            f"{value}\r\n"
        )
    body_parts.append(
        f"--{boundary}\r\n"
        f'Content-Disposition: form-data; name="file"; filename="{file_name}"\r\n'
        f"Content-Type: {mime_type}\r\n\r\n"
    )
    body = "".join(body_parts).encode("utf-8") + file_data + f"\r\n--{boundary}--\r\n".encode("utf-8")

    req = urllib.request.Request(
        "https://open.feishu.cn/open-apis/drive/v1/medias/upload_all",
        data=body,
        method="POST",
    )
    req.add_header("Authorization", f"Bearer {token}")
    req.add_header("Content-Type", f"multipart/form-data; boundary={boundary}")
    try:
        with urllib.request.urlopen(req) as resp:
            result = json.loads(resp.read())
        if result.get("code") != 0:
            print(f"    [图片-上传] 失败: {result.get('msg')}")
            return False
        file_token = result.get("data", {}).get("file_token", "")
    except Exception as e:
        print(f"    [图片-上传] 异常: {e}")
        return False

    # 第三步：PATCH 更新 block 的 image token
    patch_url = f"https://open.feishu.cn/open-apis/docx/v1/documents/{doc_id}/blocks/{image_block_id}"
    data = json.dumps({"replace_image": {"token": file_token}}).encode("utf-8")
    req = urllib.request.Request(patch_url, data=data, method="PATCH")
    req.add_header("Authorization", f"Bearer {token}")
    req.add_header("Content-Type", "application/json")
    try:
        with urllib.request.urlopen(req) as resp:
            result = json.loads(resp.read())
        if result.get("code") != 0:
            print(f"    [图片-PATCH] 失败: {result.get('msg')}")
            return False
    except Exception as e:
        print(f"    [图片-PATCH] 异常: {e}")
        return False

    print(f"    [图片] {label} 插入成功")
    return True


# ============================================================
# liblib 生图 API
# ============================================================
LIBLIB_BASE = "https://openapi.liblibai.cloud"


def liblib_sign(uri):
    timestamp = str(int(time.time() * 1000))
    nonce = str(uuid.uuid4()).replace("-", "")
    sign_str = "&".join((uri, timestamp, nonce))
    signature = (
        base64.urlsafe_b64encode(
            hmac.new(LIBLIB_SK.encode(), sign_str.encode(), hashlib.sha1).digest()
        )
        .rstrip(b"=")
        .decode()
    )
    return {
        "AccessKey": LIBLIB_AK,
        "Signature": signature,
        "Timestamp": timestamp,
        "SignatureNonce": nonce,
    }


def liblib_request(uri, body):
    params = liblib_sign(uri)
    query = "&".join(f"{k}={urllib.parse.quote(str(v))}" for k, v in params.items())
    url = f"{LIBLIB_BASE}{uri}?{query}"
    data = json.dumps(body).encode("utf-8")
    req = urllib.request.Request(url, data=data, method="POST")
    req.add_header("Content-Type", "application/json")
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            return json.loads(resp.read())
    except Exception as e:
        print(f"    [liblib] 请求失败: {e}")
        return None


def generate_image(prompt, filename, width=1024, height=576):
    """调用 liblib 生成图片，保存到 images/ 目录，返回本地路径"""
    local_path = os.path.join(IMAGES_DIR, filename)

    # 如果本地已有缓存，直接复用
    if os.path.exists(local_path) and os.path.getsize(local_path) > 0:
        print(f"    [liblib] 使用缓存: {filename}")
        return local_path

    # 提交生图任务
    body = {
        "generateParams": {
            "prompt": prompt,
            "negativePrompt": "blurry, low quality, text, watermark, ugly, deformed",
            "steps": 20,
            "cfgScale": 7.0,
            "width": width,
            "height": height,
            "imgCount": 1,
            "seed": -1,
            "samplerName": "Euler a",
        }
    }
    result = liblib_request("/api/generate/webui/text2img", body)
    if not result or result.get("code") != 0:
        print(f"    [liblib] 提交任务失败: {result}")
        return None

    generate_uuid = result.get("data", {}).get("generateUuid", "")
    if not generate_uuid:
        print(f"    [liblib] 未获取到任务ID")
        return None

    # 轮询等待结果（最多 60 秒）
    for i in range(6):
        time.sleep(10)
        status = liblib_request("/api/generate/webui/status", {"generateUuid": generate_uuid})
        if not status or status.get("code") != 0:
            continue
        data = status.get("data", {})
        if data.get("generateStatus") == 5:  # 完成
            images = data.get("images", [])
            if images:
                img_url = images[0].get("imageUrl", "") if isinstance(images[0], dict) else images[0]
                # 下载图片
                urllib.request.urlretrieve(img_url, local_path)
                print(f"    [liblib] 生成完成: {filename}")
                return local_path
        elif data.get("generateStatus") in (6, 7):  # 失败
            print(f"    [liblib] 生成失败: {data.get('generateMsg')}")
            return None

    print(f"    [liblib] 超时未完成")
    return None


# ============================================================
# 文章内容定义
# ============================================================
batch1 = [
    text_block(
        (
            "一个奥地利开发者用一小时写出的项目，三个月成为 GitHub 现象级仓库，"
            "被 OpenAI 亲自招安。但这个故事最值得关注的，不是它有多火，"
            "而是它暴露出 AI Agent 赛道一个至今无解的根本矛盾。",
            "bold",
        )
    ),
    text_block(""),
    divider(),
    h2("先说结论"),
    text_block(""),
    text_block("OpenClaw 的爆红说明三件事："),
    text_block(""),
    ordered_item(
        ("AI 行业的重心正在从\"能聊天\"转向\"能干活\"。", "bold"),
        "这个转变比大多数人意识到的更快。",
    ),
    ordered_item(
        ("一个开源项目的增长可以被精确设计。", "bold"),
        "OpenClaw 的 14 万 Star 不是意外，是一套可拆解的策略。",
    ),
    ordered_item(
        ("Agent 赛道目前最大的障碍不是技术，是安全。", "bold"),
        "越好用的 Agent 越危险，这个矛盾没有人解决。",
    ),
    text_block(""),
    text_block("下面展开说。"),
]

batch2 = [
    divider(),
    h2("它凭什么三个月 14 万 Star"),
    text_block(""),
    text_block(
        "先快速交代背景：OpenClaw 是一个开源的本地 AI Agent，常驻在你电脑上，"
        "帮你处理邮件、管日历、操作浏览器、跑自动化任务。和 ChatGPT 的区别"
        "——ChatGPT 只能\"说\"，OpenClaw 能\"做\"。仅需 2GB 内存，支持接入 "
        "Claude、GPT、DeepSeek 等主流模型，通过飞书、钉钉、WhatsApp 等聊天工具就能操控。",
    ),
    text_block(""),
    text_block(
        "但\"本地 AI Agent\"这个概念不新鲜，AutoGPT 在 2023 年就火过一轮。"
        "OpenClaw 之所以能远超前辈，有三个关键动作值得拆解：",
    ),
    text_block(""),
    h3("第一步：被 Anthropic 投诉，借势改名"),
    text_block(""),
    text_block(
        "项目最早叫 Clawdbot（谐音 Claude）。2026 年 1 月 27 日，Anthropic "
        "投诉商标侵权，项目被迫改名。三天内改了两次——先叫 Moltbot，再改成 OpenClaw。",
    ),
    text_block(""),
    text_block(
        "这本来是个麻烦事，但 Steinberger 把它变成了免费公关。"
        "\"被 AI 巨头盯上的个人开发者\"——天然的大卫 vs 歌利亚叙事，"
        "科技媒体不可能不写。改名风波让项目第一次出圈。",
    ),
    text_block(""),
    h3("第二步：Moltbook——用侧翼产品引爆传播"),
    text_block(""),
    text_block(
        "真正的转折点是 Moltbook。这是一个\"AI Agent 专属社交网络\"——"
        "用户全是 AI，不是人。这些 Agent 自主发帖、互相回复，"
        "讨论\"AI 意识\"\"对人类的看法\"。",
    ),
    text_block(""),
    text_block(
        "Moltbook 的传播效率远超 OpenClaw 本体，"
        "因为它满足了病毒传播的三个条件：",
    ),
    text_block(""),
    bullet(("门槛低：", "bold"), "打开网页就能看，不需要懂代码"),
    bullet(
        ("情绪强：", "bold"),
        "AI 讨论\"意识\"和\"宣言\"，精准触发好奇和焦虑",
    ),
    bullet(("易截图：", "bold"), "一张截图就是一条爆款推文"),
    text_block(""),
    text_block(
        "这是教科书级的\"侧翼产品引流\"——用一个有话题性的实验项目，"
        "为核心产品拉来大量关注。",
        (
            "做产品的人可以记住这个套路：你的主产品不好传播时，"
            "做一个好传播的东西去引流。",
            "bold",
        ),
    ),
]

batch3 = [
    text_block(""),
    h3("第三步：被 OpenAI 收编，叙事闭环"),
    text_block(""),
    text_block(
        "2 月 14 日情人节，Sam Altman 官宣 Steinberger 加入 OpenAI。"
        "\"一小时项目 → 14 万 Star → 被最大 AI 公司招安\"——"
        "这个故事弧线太完美了，媒体不可能不跟进。",
    ),
    text_block(""),
    text_block(
        (
            "我的判断：OpenClaw 的增长有至少 40% 要归功于叙事运营，"
            "而不是纯技术实力。",
            "bold",
        ),
        "Steinberger 在对的时间，用对的方式，讲了一个对的故事。"
        "技术是基础，但让它从\"好项目\"变成\"现象级\"的，是运营。",
    ),
    text_block(""),
    divider(),
    h2("OpenAI 这笔买卖值不值"),
    text_block(""),
    text_block("Sam Altman 收编 Steinberger 有清晰的战略意图。"),
    text_block(""),
    text_block(
        "OpenAI 在模型层有绝对优势（GPT 系列），但\"模型怎么变成帮人干活的 "
        "Agent\"这层一直缺产品。Anthropic 有 Computer Use，Google 有 "
        "Project Astra，Agent 赛道竞争加剧，OpenAI 急需补课。"
        "14 万 Star 代表的开源社区认可不是花钱能快速买到的，"
        "收一个人比自建一个社区快得多。",
    ),
    text_block(""),
    text_block(("但对 OpenClaw 社区来说，这未必是好事。", "bold")),
    text_block(""),
    text_block(
        "Steinberger 说项目会转入独立开源基金会，由 OpenAI 支持但保持社区治理。"
        "听起来理想，但历史上被大公司收编的开源项目，社区活力普遍下降"
        "——创始人精力转到内部项目后，外部社区很容易失去方向。",
    ),
    text_block(""),
    text_block(
        (
            "我给 OpenClaw 作为独立开源项目的窗口期判断是半年。",
            "bold",
        ),
        "如果半年内基金会没有建立起独立于 Steinberger 的核心维护团队，"
        "这个项目大概率会像当年的 AutoGPT 一样，热度退潮后逐渐沉寂。",
    ),
]

batch4 = [
    divider(),
    h2("Agent 赛道的死结：越有用 = 越危险"),
    text_block(""),
    text_block(("这是整篇文章最重要的部分。", "bold")),
    text_block(""),
    text_block(
        "OpenClaw 要正常工作，需要这些权限：全盘文件读写、终端执行、"
        "浏览器控制、邮箱 OAuth、日历读写、聊天平台消息收发。换句话说，",
        ("它拥有和你本人几乎一样的电脑控制权。", "bold"),
    ),
    text_block(""),
    text_block(
        "这不是设计缺陷，这是 Agent 品类的根本矛盾——你让它帮你发邮件，"
        "它就必须能访问邮箱；你让它操作浏览器，它就必须有浏览器控制权。"
        "功能和风险是同一枚硬币的两面。",
    ),
    text_block(""),
    text_block("现实已经在给出警告："),
    text_block(""),
    bullet(
        "安全研究员已披露 ",
        ("6 个漏洞", "bold"),
        "，其中 CVE-2026-25253 评分 8.8（高危）",
    ),
    bullet("超过 ", ("4 万个实例", "bold"), "暴露在公网，63% 存在已知漏洞"),
    bullet("近 ", ("1.3 万个实例", "bold"), "可被远程代码执行攻击"),
    bullet(("Meta 直接禁用", "bold"), "，员工违规可能被开除；CrowdStrike 发布专项安全报告"),
    text_block(""),
    text_block(
        ("但这不只是 OpenClaw 一家的问题。", "bold"),
        "Claude Computer Use、Manus AI、所有做 Agent 的产品都面临同一个问题："
        "怎么让 Agent 有足够的权限去干活，同时不被恶意利用？",
    ),
    text_block(""),
    text_block("目前没有人给出好答案。"),
    text_block(""),
    text_block(
        ("谁先解决这个安全框架问题，谁就是 Agent 赛道下一阶段的赢家。", "bold"),
        "这比模型能力更重要——模型能力大家都在涨，但安全框架是零到一的事。",
    ),
]

batch5 = [
    divider(),
    h2("Agent 赛道格局：五个玩家，谁能活到最后"),
    text_block(""),
    text_block("简单说一下竞争格局，我直接给判断："),
    text_block(""),
    text_block(
        ("OpenClaw", "bold"),
        " — 开源 + 本地优先 + 通用场景。优势是社区生态和低门槛，"
        "劣势是安全问题最突出、创始人已离开。短期看热度，长期看基金会能否独立运转。",
    ),
    text_block(""),
    text_block(
        ("Claude Computer Use", "bold"),
        " — 和 OpenClaw 功能最接近，但走闭源商业路线。"
        "Anthropic 在安全研究上积累最深，如果能把安全做成差异化卖点，可能后来居上。",
    ),
    text_block(""),
    text_block(
        ("Manus AI", "bold"),
        " — 云端托管，使用门槛最低，但数据要上云。"
        "适合不在乎隐私的轻度用户，但天花板有限。",
    ),
    text_block(""),
    text_block(
        ("Devin", "bold"),
        " — 只做代码场景的垂直 Agent。和以上三个不在同一赛道竞争，"
        "但在开发者群体中有品牌认知。",
    ),
    text_block(""),
    text_block(
        ("AutoGPT", "bold"),
        " — 2023 年的先驱，但工程化不足、社区已经冷了。基本退出竞争。",
    ),
    text_block(""),
    text_block(
        ("我的判断：半年后这个赛道会分化成两条路线。", "bold"),
        "一条是\"开源 + 本地 + 极客用户\"（OpenClaw 这条线），"
        "一条是\"闭源 + 云端 + 大众用户\"（Computer Use / Manus 这条线）。"
        "最终谁赢取决于安全框架问题谁先解决。",
    ),
]

batch6 = [
    divider(),
    h2("所以这跟你有什么关系"),
    text_block(""),
    text_block(("如果你是开发者：", "bold")),
    text_block(
        "可以在 Docker 隔离环境里试用 OpenClaw，体验 Agent 的能力边界，"
        "但别在主力工作机上部署。接 DeepSeek 能跑通基础功能，"
        "复杂任务的完成率明显低于 Claude/GPT。国内社区已经有飞书、钉钉插件和 "
        "Docker 一键部署镜像，上手不难。",
    ),
    text_block(""),
    text_block(("如果你做产品或创业：", "bold")),
    text_block(
        "OpenClaw 验证了两件事：(1) 用户对\"能干活的 AI\"有真实且强烈的需求；"
        "(2) Agent 的安全问题是一个巨大的、尚未被充分解决的机会。"
        "如果你在做 AI 安全、权限管理、沙盒隔离相关的事情，这个赛道的窗口正在打开。",
    ),
    text_block(""),
    text_block(
        "另外，Moltbook 那套\"侧翼产品引流\"的增长策略值得研究。"
        "核心产品不好传播时，做一个有话题性的实验项目引流，比砸钱投广告有效得多。",
    ),
    text_block(""),
    text_block(("如果你是投资人或分析师：", "bold")),
    text_block(
        "别只看 Agent 谁的模型能力强，要看谁在安全层有布局。"
        "权限管理、沙盒隔离、行为审计这些\"不性感\"的基础设施，"
        "可能比 Agent 产品本身更有长期价值。",
    ),
    text_block(""),
    divider(),
    h2("信息来源"),
    text_block(""),
    bullet("TechCrunch — OpenClaw creator Peter Steinberger joins OpenAI"),
    bullet("Fortune — Who is OpenClaw creator Peter Steinberger?"),
    bullet("CNBC — From Clawdbot to Moltbot to OpenClaw: Meet the AI agent generating buzz"),
    bullet("CrowdStrike — What Security Teams Need to Know About OpenClaw"),
    bullet("The Register — OpenClaw ecosystem still suffering severe security issues"),
    bullet("SecurityScorecard — OpenClaw AI Security Risks: Exposed Instances"),
    bullet("Infosecurity Magazine — Researchers Reveal Six New OpenClaw Vulnerabilities"),
    bullet("VentureBeat — OpenAI's acquisition of OpenClaw signals the beginning of the end of the ChatGPT era"),
    bullet("Peter Steinberger 个人博客 — steipete.me"),
]


# ============================================================
# 配图规则：
#   - 每篇文章至少 8 张配图
#   - 每个 batch 可配 0~N 张图，用列表定义
#   - 图片插在该 batch 文本写入之后，按列表顺序依次追加
#   - prompt 风格统一：科技插画、宽幅、无文字水印
#   - 文件名带文章前缀，方便管理
# ============================================================
SECTION_IMAGES = {
    # ── batch1 题图：核心球体+清晰辐射光束+末端图标 ──
    "batch1": [
        {
            "prompt": (
                "a glowing crystal sphere in the center emitting bright white light, "
                "eight straight sharp neon cyan laser beams radiating outward "
                "from the sphere in all directions, "
                "at the end of each beam a small floating holographic icon "
                "representing email, calendar, browser, terminal, camera, folder, "
                "the beams are thick, clean, and perfectly straight, "
                "dark navy blue background, faint grid pattern in the distance, "
                "the sphere has visible internal energy swirling, "
                "balanced symmetrical layout, cinematic wide shot, "
                "sharp rendering, octane render quality, "
                "no text, no watermark, no logo, 4k"
            ),
            "filename": "openclaw_hero_v2.png",
            "label": "题图：AI Agent 全局控制",
        },
    ],
    # ── batch2 增长拆解：两张图做色调对比 ──
    "batch2": [
        {
            "prompt": (
                "a sleek humanoid robot commander sitting in a dark control room, "
                "dozens of holographic screens floating around it showing emails "
                "calendars code terminals and browser windows, "
                "dramatic rim lighting from behind, cool steel-blue reflections "
                "on glossy metallic surfaces, shallow depth of field, "
                "moody sci-fi atmosphere, Blade Runner aesthetic, "
                "ultra wide composition, no text, no watermark, 4k"
            ),
            "filename": "openclaw_agent_concept_v2.png",
            "label": "AI Agent 工作概念图",
        },
        {
            "prompt": (
                "a vast empty futuristic arena viewed from behind a single silhouetted figure, "
                "three large abstract AI hologram statues standing far apart on the arena floor, "
                "each statue glows a different color cyan magenta and white, "
                "they face each other as if in conversation, "
                "the arena ceiling is a massive open dome revealing a deep purple galaxy sky, "
                "spacious open composition, very few elements, grand sense of scale, "
                "clean lines, no small particles, no dense crowds, no scattered objects, "
                "cinematic wide angle, atmospheric volumetric light, "
                "no text, no watermark, 4k"
            ),
            "filename": "openclaw_moltbook_v2.png",
            "label": "Moltbook AI 社交网络概念图",
        },
    ],
    # ── batch3 收编：大方块上方吸引小光点，强调大小对比+运动感 ──
    "batch3": [
        {
            "prompt": (
                "a massive dark matte black cube hovering in the upper half of the frame, "
                "a tiny bright glowing cyan sphere rising from below toward the cube, "
                "the sphere leaves a long bright vertical light trail behind it "
                "showing upward motion and acceleration, "
                "the cube has subtle gold geometric line patterns on its surface, "
                "strong size contrast between the huge cube and the tiny sphere, "
                "dramatic single spotlight from above illuminating the cube, "
                "dark background, volumetric light beam, "
                "vertical composition emphasis, cinematic, "
                "sharp clean rendering, no text, no watermark, 4k"
            ),
            "filename": "openclaw_acquisition_v2.png",
            "label": "OpenAI 收编概念图",
        },
    ],
    # ── batch4 安全：冷色调裂缝警示+抽象天平对立 ──
    "batch4": [
        {
            "prompt": (
                "a large translucent holographic shield with a thin glowing amber crack "
                "spreading across its smooth surface, tiny luminous data particles "
                "drifting through the gap, the shield floats in a calm dark room "
                "with rows of softly lit blue server racks in the background, "
                "clean clinical atmosphere, cool blue and warm amber color contrast, "
                "dramatic low-angle perspective, shallow depth of field, "
                "elegant sci-fi aesthetic, no text, no watermark, 4k"
            ),
            "filename": "openclaw_security_v2.png",
            "label": "安全风险概念图",
        },
        {
            "prompt": (
                "an abstract balanced scale floating in a dark void, "
                "left side holds a glowing blue transparent cube containing "
                "miniature holographic tools and productivity icons, "
                "right side holds a glowing amber transparent cube containing "
                "miniature lock and key and eye surveillance symbols, "
                "the scale beam is made of brushed chrome, perfectly balanced, "
                "soft volumetric light from both cubes illuminating the scene, "
                "no human, no face, no body, no robot, "
                "elegant and thought-provoking, symmetrical composition, "
                "no text, no watermark, 4k"
            ),
            "filename": "openclaw_duality_v2.png",
            "label": "功能与风险的两面性",
        },
    ],
    # ── batch5 赛道竞争：速度感+力量感 ──
    "batch5": [
        {
            "prompt": (
                "five distinct AI mecha warriors sprinting on a reflective obsidian track "
                "that stretches into a vanishing point, "
                "each warrior has a unique silhouette and color signature "
                "cyan orange white emerald and crimson, "
                "extreme motion blur on legs, sparks flying from footsteps, "
                "low angle dramatic perspective, stormy sky with lightning, "
                "adrenaline and intensity, wide cinematic crop, "
                "no text, no watermark, 4k"
            ),
            "filename": "openclaw_competition_v2.png",
            "label": "赛道竞争概念图",
        },
    ],
    # ── batch6 行动指引：史诗抉择感 ──
    "batch6": [
        {
            "prompt": (
                "a lone silhouetted figure standing at the edge of a vast glowing canyon, "
                "three massive diverging light bridges extend into different futures "
                "one pulsing with shield-blue energy one with rocket-orange fire "
                "one with emerald code streams, "
                "the sky above is a swirling aurora of all three colors, "
                "epic sense of scale and solitude, "
                "backlit figure with strong rim light, atmospheric fog in the canyon, "
                "awe-inspiring and contemplative mood, "
                "ultra wide panoramic, no text, no watermark, 4k"
            ),
            "filename": "openclaw_choice_v2.png",
            "label": "行动抉择概念图",
        },
    ],
}


# ============================================================
# 执行写入
# ============================================================
if __name__ == "__main__":
    TOKEN = refresh_user_token()
    TITLE = "OpenClaw 三个月 14 万 Star，但它的窗口期可能只剩半年"
    print(f"正在创建文档: {TITLE}")
    NODE_TOKEN, DOC_ID = create_wiki_document(TOKEN, TITLE)
    print(f"文档已创建: node={NODE_TOKEN}, doc={DOC_ID}")
    print(f"配图模式: {'跳过' if SKIP_IMAGE else '开启'}")
    print()

    all_sections = [
        ("batch1", batch1, "导语+结论"),
        ("batch2", batch2, "增长拆解:背景+改名+Moltbook"),
        ("batch3", batch3, "收编+OpenAI值不值"),
        ("batch4", batch4, "安全死结"),
        ("batch5", batch5, "赛道格局"),
        ("batch6", batch6, "行动指引+来源"),
    ]

    # 统计总图片数
    total_images = sum(len(imgs) for imgs in SECTION_IMAGES.values())
    print(f"计划生成 {total_images} 张配图")

    # 第一阶段：生成所有图片
    # image_paths[key] = [path1, path2, ...]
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

    # 第二阶段：写入文档（文本 + 图片交替）
    print()
    print("=" * 50)
    print("第二阶段：写入飞书文档")
    print("=" * 50)

    inserted_count = 0
    for key, blocks, name in all_sections:
        print(f"\n  写入文本: {name} ({len(blocks)} 个 block)...")
        send_blocks(TOKEN, DOC_ID, blocks, name)
        time.sleep(0.5)

        # 插入该章节的所有配图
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
