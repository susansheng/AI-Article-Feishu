# OpenClaw 三个月 14 万 Star，但它的窗口期可能只剩半年

**一个奥地利开发者用一小时写出的项目，三个月成为 GitHub 现象级仓库，被 OpenAI 亲自招安。但这个故事最值得关注的，不是它有多火，而是它暴露出 AI Agent 赛道一个至今无解的根本矛盾。**

---

## 先说结论

OpenClaw 的爆红说明三件事：

1. **AI 行业的重心正在从"能聊天"转向"能干活"。** 这个转变比大多数人意识到的更快。
2. **一个开源项目的增长可以被精确设计。** OpenClaw 的 14 万 Star 不是意外，是一套可拆解的策略。
3. **Agent 赛道目前最大的障碍不是技术，是安全。** 越好用的 Agent 越危险，这个矛盾没有人解决。

下面展开说。

---

## 它凭什么三个月 14 万 Star

先快速交代背景：OpenClaw 是一个开源的本地 AI Agent，常驻在你电脑上，帮你处理邮件、管日历、操作浏览器、跑自动化任务。和 ChatGPT 的区别——ChatGPT 只能"说"，OpenClaw 能"做"。仅需 2GB 内存，支持接入 Claude、GPT、DeepSeek 等主流模型，通过飞书、钉钉、WhatsApp 等聊天工具就能操控。

但"本地 AI Agent"这个概念不新鲜，AutoGPT 在 2023 年就火过一轮。OpenClaw 之所以能远超前辈，有三个关键动作值得拆解：

### 第一步：被 Anthropic 投诉，借势改名

项目最早叫 Clawdbot（谐音 Claude）。2026 年 1 月 27 日，Anthropic 投诉商标侵权，项目被迫改名。三天内改了两次——先叫 Moltbot，再改成 OpenClaw。

这本来是个麻烦事，但 Steinberger 把它变成了免费公关。"被 AI 巨头盯上的个人开发者"——天然的大卫 vs 歌利亚叙事，科技媒体不可能不写。改名风波让项目第一次出圈。

### 第二步：Moltbook——用侧翼产品引爆传播

真正的转折点是 Moltbook。这是一个"AI Agent 专属社交网络"——用户全是 AI，不是人。这些 Agent 自主发帖、互相回复，讨论"AI 意识""对人类的看法"。

Moltbook 的传播效率远超 OpenClaw 本体，因为它满足了病毒传播的三个条件：

- **门槛低**：打开网页就能看，不需要懂代码
- **情绪强**：AI 讨论"意识"和"宣言"，精准触发好奇和焦虑
- **易截图**：一张截图就是一条爆款推文

这是教科书级的"侧翼产品引流"——用一个有话题性的实验项目，为核心产品拉来大量关注。**做产品的人可以记住这个套路：你的主产品不好传播时，做一个好传播的东西去引流。**

### 第三步：被 OpenAI 收编，叙事闭环

2 月 14 日情人节，Sam Altman 官宣 Steinberger 加入 OpenAI。"一小时项目 → 14 万 Star → 被最大 AI 公司招安"——这个故事弧线太完美了，媒体不可能不跟进。

**我的判断：OpenClaw 的增长有至少 40% 要归功于叙事运营，而不是纯技术实力。** Steinberger 在对的时间，用对的方式，讲了一个对的故事。技术是基础，但让它从"好项目"变成"现象级"的，是运营。

---

## OpenAI 这笔买卖值不值

Sam Altman 收编 Steinberger 有清晰的战略意图。

OpenAI 在模型层有绝对优势（GPT 系列），但"模型怎么变成帮人干活的 Agent"这层一直缺产品。Anthropic 有 Computer Use，Google 有 Project Astra，Agent 赛道竞争加剧，OpenAI 急需补课。14 万 Star 代表的开源社区认可不是花钱能快速买到的，收一个人比自建一个社区快得多。

**但对 OpenClaw 社区来说，这未必是好事。**

Steinberger 说项目会转入独立开源基金会，由 OpenAI 支持但保持社区治理。听起来理想，但历史上被大公司收编的开源项目，社区活力普遍下降——创始人精力转到内部项目后，外部社区很容易失去方向。

**我给 OpenClaw 作为独立开源项目的窗口期判断是半年。** 如果半年内基金会没有建立起独立于 Steinberger 的核心维护团队，这个项目大概率会像当年的 AutoGPT 一样，热度退潮后逐渐沉寂。

---

## Agent 赛道的死结：越有用 = 越危险

**这是整篇文章最重要的部分。**

OpenClaw 要正常工作，需要这些权限：全盘文件读写、终端执行、浏览器控制、邮箱 OAuth、日历读写、聊天平台消息收发。换句话说，**它拥有和你本人几乎一样的电脑控制权。**

这不是设计缺陷，这是 Agent 品类的根本矛盾——你让它帮你发邮件，它就必须能访问邮箱；你让它操作浏览器，它就必须有浏览器控制权。功能和风险是同一枚硬币的两面。

现实已经在给出警告：

- 安全研究员已披露 **6 个漏洞**，其中 CVE-2026-25253 评分 8.8（高危）
- 超过 **4 万个实例**暴露在公网，63% 存在已知漏洞
- 近 **1.3 万个实例**可被远程代码执行攻击
- **Meta 直接禁用**，员工违规可能被开除；CrowdStrike 发布专项安全报告

**但这不只是 OpenClaw 一家的问题。** Claude Computer Use、Manus AI、所有做 Agent 的产品都面临同一个问题：怎么让 Agent 有足够的权限去干活，同时不被恶意利用？

目前没有人给出好答案。

**谁先解决这个安全框架问题，谁就是 Agent 赛道下一阶段的赢家。** 这比模型能力更重要——模型能力大家都在涨，但安全框架是零到一的事。

---

## Agent 赛道格局：五个玩家，谁能活到最后

简单说一下竞争格局，我直接给判断：

**OpenClaw** — 开源 + 本地优先 + 通用场景。优势是社区生态和低门槛，劣势是安全问题最突出、创始人已离开。短期看热度，长期看基金会能否独立运转。

**Claude Computer Use** — 和 OpenClaw 功能最接近，但走闭源商业路线。Anthropic 在安全研究上积累最深，如果能把安全做成差异化卖点，可能后来居上。

**Manus AI** — 云端托管，使用门槛最低，但数据要上云。适合不在乎隐私的轻度用户，但天花板有限。

**Devin** — 只做代码场景的垂直 Agent。和以上三个不在同一赛道竞争，但在开发者群体中有品牌认知。

**AutoGPT** — 2023 年的先驱，但工程化不足、社区已经冷了。基本退出竞争。

**我的判断：半年后这个赛道会分化成两条路线。** 一条是"开源 + 本地 + 极客用户"（OpenClaw 这条线），一条是"闭源 + 云端 + 大众用户"（Computer Use / Manus 这条线）。最终谁赢取决于安全框架问题谁先解决。

---

## 所以这跟你有什么关系

**如果你是开发者：**
可以在 Docker 隔离环境里试用 OpenClaw，体验 Agent 的能力边界，但别在主力工作机上部署。接 DeepSeek 能跑通基础功能，复杂任务的完成率明显低于 Claude/GPT。国内社区已经有飞书、钉钉插件和 Docker 一键部署镜像，上手不难。

**如果你做产品或创业：**
OpenClaw 验证了两件事：(1) 用户对"能干活的 AI"有真实且强烈的需求；(2) Agent 的安全问题是一个巨大的、尚未被充分解决的机会。如果你在做 AI 安全、权限管理、沙盒隔离相关的事情，这个赛道的窗口正在打开。

另外，Moltbook 那套"侧翼产品引流"的增长策略值得研究。核心产品不好传播时，做一个有话题性的实验项目引流，比砸钱投广告有效得多。

**如果你是投资人或分析师：**
别只看 Agent 谁的模型能力强，要看谁在安全层有布局。权限管理、沙盒隔离、行为审计这些"不性感"的基础设施，可能比 Agent 产品本身更有长期价值。

---

## 信息来源

- TechCrunch — OpenClaw creator Peter Steinberger joins OpenAI
- Fortune — Who is OpenClaw creator Peter Steinberger?
- CNBC — From Clawdbot to Moltbot to OpenClaw: Meet the AI agent generating buzz
- CrowdStrike — What Security Teams Need to Know About OpenClaw
- The Register — OpenClaw ecosystem still suffering severe security issues
- SecurityScorecard — OpenClaw AI Security Risks: Exposed Instances
- Infosecurity Magazine — Researchers Reveal Six New OpenClaw Vulnerabilities
- VentureBeat — OpenAI's acquisition of OpenClaw signals the beginning of the end of the ChatGPT era
- Peter Steinberger 个人博客 — steipete.me
