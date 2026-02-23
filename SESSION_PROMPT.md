# 会话延续提示词 — AI 科技资讯公众号项目

请阅读以下项目上下文，然后继续我们的工作。

---

## 一、项目概况

我在做一个**微信公众号**，赛道是 AI 科技资讯（软件+机器人），内容来源是海外 YouTube 频道、Newsletter、播客等。

**核心模式：** 多信源交叉整合 + 原创分析，不做翻译搬运，规避版权风险。

**项目代码目录：** `/Users/sxsheng/Documents/代码/写文章/`
**GitHub 仓库：** `susansheng/AI-Article-Feishu`

---

## 二、文件结构

```
/Users/sxsheng/Documents/代码/写文章/
├── .gitignore              # 忽略 config.json, images/, __pycache__
├── config.json             # 飞书 + liblib 凭证（不提交 git）
├── config.example.json     # 凭证模板
├── feishu_write.py         # 主脚本：文章写入飞书 + 自动配图
├── feishu_insert_image.py  # 独立图片插入工具（调试用）
├── liblib_test.py          # liblib API 连通性测试
├── openclaw_article.md     # 第一篇文章 Markdown 备份
├── images/                 # 生成的配图缓存（不提交 git）
└── SESSION_PROMPT.md       # 本文件
```

---

## 三、已验证通的技术链路

### 3.1 飞书文档写入

- **飞书应用：** AI科技资讯前沿（App ID: cli_a910467db0b8dcb3）
- **知识库：** space_id=7549583210091610131，AI资讯节点 node_token=JEkjwhp2Zi12JskDDDucJGWqnzg
- **OAuth：** 用 refresh_token 刷新 user_access_token（refresh_token 有效期 30 天，自动更新到 config.json）
- **写入流程：**
  1. refresh_user_token() → 获取 user_access_token
  2. create_wiki_document() → 在 AI资讯节点下创建新文档
  3. send_blocks() → 分批写入内容（text/heading/bullet/quote/divider 等 block 类型）
- **图片插入流程（三步）：**
  1. 创建空 image block（block_type=27, image={}）→ 拿到 block_id
  2. 上传图片（POST drive/v1/medias/upload_all, parent_type=docx_image, parent_node=block_id）
  3. PATCH 更新 block（replace_image: {token: file_token}）

### 3.2 liblib 生图 API

- **平台：** liblib.art（已购买会员）
- **域名：** `https://openapi.liblibai.cloud`
- **认证：** HMAC-SHA1 签名
  - 签名字符串：`URI & Timestamp & SignatureNonce`（&拼接）
  - UUID nonce 去连字符
  - base64 用 urlsafe_b64encode，去尾部 `=`
- **两个接口：**
  - `POST /api/generate/webui/text2img` → 提交任务，返回 generateUuid
  - `POST /api/generate/webui/status` → 轮询状态，generateStatus=5 时完成，从 images[0].imageUrl 获取图片 URL
- **消耗：** 约 3 积分/张
- **凭证保存在 config.json：** liblib_access_key, liblib_secret_key

### 3.3 完整写作流程

```
Claude Code（研究+写稿+生成 prompt）
    ↓
liblib API（根据 prompt 生成配图，下载到 images/）
    ↓
飞书 API（创建文档 → 交替写入文本和图片）
```

`feishu_write.py` 支持 `--no-image` 参数跳过配图，仅写纯文本。

---

## 四、配图机制

### 规则
- 每篇文章**至少 8 张配图**
- 在 `SECTION_IMAGES` 字典中定义，每个 batch key 对应一个图片列表
- 图片 prompt 风格统一：科技插画、宽幅（1024x576）、无文字水印
- 写入顺序：写完一个 batch 的文本 → 依次插入该 batch 的所有配图
- 生成的图片缓存在 `images/` 目录，同名文件自动复用

### SECTION_IMAGES 结构示例
```python
SECTION_IMAGES = {
    "batch1": [
        {"prompt": "...", "filename": "xxx_hero.png", "label": "题图"},
    ],
    "batch2": [
        {"prompt": "...", "filename": "xxx_concept1.png", "label": "概念图1"},
        {"prompt": "...", "filename": "xxx_concept2.png", "label": "概念图2"},
    ],
    # ...
}
```

---

## 五、文章写作方法论

### 目标读者
产品经理/创业者、开发者、投资人/分析师——他们不缺信息，缺的是判断。

### 写作原则
1. **观点驱动，不做百科：** 每篇文章有明确主线和判断，不平铺直叙
2. **结论先行：** 开头就给出核心判断，不把观点藏在最后
3. **判断贯穿全文：** "我的判断"不是结尾彩蛋，而是全文的骨架
4. **拆解 > 描述：** 不只说"发生了什么"，要说"为什么能成"
5. **行动指引：** 末尾按读者类型（开发者/创业者/投资人）给具体建议
6. **多信源交叉：** 不依赖单一信源，用自己的语言重述事实
7. **信息来源列在末尾：** 媒体名+文章标题，不放原文链接

### 文章结构模板
```
标题：有判断、有悬念（不超过 30 字）
导语：一句话概括 + bold
先说结论：3 条核心判断
正文章节 x 3-4：每节有明确观点，不只是信息罗列
行动指引：按读者类型分段
信息来源
```

---

## 六、已完成的文章

### 第一篇：OpenClaw
- **标题：** OpenClaw 三个月 14 万 Star，但它的窗口期可能只剩半年
- **Markdown 备份：** `/Users/sxsheng/Documents/代码/写文章/openclaw_article.md`
- **已写入飞书知识库**（含 8 张 AI 生成配图）
- **章节结构：** 先说结论 → 增长拆解（改名借势/Moltbook引流/收编闭环）→ OpenAI值不值 → 安全死结 → 赛道格局 → 行动指引

---

## 七、待继续的工作

1. **写更多文章** — 可以给选题或视频链接，出稿后写入飞书
2. **自动化工作流** — yt-dlp 抓字幕 → AI 总结 → 自动写入飞书（尚未开始）
3. **配图质量优化** — 可以在 liblib 上选择特定模型（通过 checkPointId），或调整 prompt 模板
4. **数据图表** — matplotlib/PIL 生成数据可视化图表（未实现，适用于有具体数据的文章）

---

## 八、飞书授权链接（refresh_token 过期时用）

```
https://open.feishu.cn/open-apis/authen/v1/authorize?app_id=cli_a910467db0b8dcb3&redirect_uri=https://open.feishu.cn&scope=wiki:wiki%20docx:document%20docs:document.media:upload
```

---

## 九、沟通偏好

- 用中文交流，代码注释中文
- Git commit message 用中文 + conventional commit 前缀
- 不用 emoji，简洁直接
- 敢下判断，不要面面俱到的废话
