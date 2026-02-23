# Claude Code 一年 25 亿，Anthropic 的「既当裁判又下场」困局

**一个研究预览工具，一年做到 25 亿美元年化收入，成为开发者工具史上增速最快的产品之一。但让 Anthropic 头疼的不是怎么赚更多，而是它每多赚一块钱，就离自己的 API 客户远一步。**

---

## 先说结论

这件事说明三个问题：

1. **AI 编码工具正从"帮你补全"变成"替你干活"。** Claude Code 是这个范式切换的标志性产品——它不是更好的自动补全，它是一个住在你终端里的程序员。
2. **Anthropic 同时做平台（卖 API 给 Cursor）和做产品（用 Claude Code 抢 Cursor 的用户），是精明但危险的一步。** 苹果 App Store 的剧本，正在 AI 编码赛道重演。
3. **这场博弈的终局不取决于谁的工具更好用，而取决于谁控制底层模型。** 控制模型的人，随时可以掀桌。

下面展开说。

---

## 一年从 0 到 25 亿：它做对了什么

先说背景。Claude Code 是 Anthropic 在 2025 年 2 月推出的终端编码工具。和你用的 ChatGPT 写代码的区别：ChatGPT 只能在对话框里给你看代码，Claude Code 直接在你的电脑上读文件、写代码、跑测试、提交 Git。不是"帮你写"，是"替你写完"。

一年做到 25 亿美元年化收入（占 Anthropic 总收入 140 亿的 18%），有三个关键决策值得拆解：

### 第一步：选 CLI 不选 IDE——看似反直觉，实际是神来之笔

市面上的 AI 编码工具几乎都选了 IDE 路线：Cursor 做了一个独立编辑器，GitHub Copilot 嵌入 VS Code，Windsurf 也做了自己的 IDE。Anthropic 反其道而行，做了一个终端命令行工具。

为什么？因为 Cursor 和 Windsurf 都是 Anthropic 的 API 付费客户。做 IDE 等于直接向金主开战。CLI 是一个巧妙的侧翼进攻——看起来和 IDE 不在同一品类，但实际上蚕食同样的用户群。

**做产品的人可以记住这个逻辑：不跟客户正面撞，但悄悄包抄他们的用户。**

### 第二步：用自家最强模型做护城河

Claude Code 默认使用 Claude 最新最强的模型。Cursor 用户用 Sonnet（中端），Claude Code 用户用 Opus（旗舰）。这不是技术差距，是供应链优势——你永远不可能在别人的平台上拿到和平台方一样的资源。

SWE-bench（业界标准编码评测）得分从 2024 年的 50% 飙到 2025 年的 80%+。这个速度意味着 AI 编码不是在线性进步，而是在指数级逼近"能独立完成真实开发任务"的临界点。

### 第三步：企业渗透——让 CTO 买单，不让程序员自费

Claude Code 快速补齐了 SSO、角色权限、管理员控制面板等企业功能。目标不是成为程序员的个人玩具，而是开发团队的标准基础设施。企业订阅已占收入一半以上。

**我的判断：Claude Code 的增长不是意外，是三步精心设计的棋——用 CLI 避免正面冲突，用模型优势制造体验差距，用企业功能锁定付费能力最强的客户。**

---

## 既当裁判又下场

**这是本文最核心的矛盾。**

Anthropic 有两个身份。第一个：平台方。它把 Claude 模型通过 API 卖给 Cursor、Windsurf、GitHub Copilot。这些工具每调用一次 Claude，Anthropic 都赚钱。第二个：选手。它自己做 Claude Code，直接和这些客户抢同一批开发者。

这两个身份的冲突，在 2026 年 1 月集中爆发。

**1 月 9 日**，Anthropic 部署技术限制，阻止第三方工具使用 Claude Pro/Max 订阅。OpenCode——5.6 万 GitHub Star 的开源编码工具——一夜瘫痪。Cursor 用户也受波及。

**1 月 22 日**，开发者 Hugo Daniel 因做了一个自动生成 Claude Code 配置文件的脚手架工具，被直接封号，退款 220 欧元，零解释。

还有一个持续的怨言：Claude Code 的 token 消耗完全不透明。一个简单任务可能在后台消耗数万 token，有开发者形容"账单像黑箱"。更讽刺的是，当开发者在 Anthropic 的 Discord 频道抱怨速率限制时，批评言论被版主删除。

本质是什么？**Anthropic 在用平台权力保护自己的产品。** 它既制定规则（控制谁能用 Claude 模型），又在规则下参与竞争。和苹果一模一样——苹果既运营 App Store（制定规则、抽成 30%），又自己做 Apple Music 和开发者直接竞争。

但区别在于：苹果有 iPhone 硬件锁定，开发者骂归骂，离不开 iOS 生态。**Anthropic 没有这个锁定力。** 开发者可以随时切到 GPT、Gemini 或者开源模型。

这就是 Anthropic 的困局：**想学苹果的玩法，但还没有苹果的锁定能力。** 动作太激进，开发者会用脚投票。

---

## 控制模型的人可以掀桌

**这是整篇文章最重要的判断。**

拉远视角，AI 编码赛道的底层结构是这样的：

**第一阵营——有模型的：**
- Anthropic：Claude Code + Claude 模型
- OpenAI：Codex + GPT 模型
- Google：Gemini Code Assist + Gemini 模型

**第二阵营——没模型的：**
- Cursor：依赖 Claude/GPT API
- Windsurf：依赖 Claude/GPT API
- GitHub Copilot：背靠微软，但模型来自 OpenAI

第一阵营的共同点：同时控制模型和工具。它们可以给自己的工具优先用最强模型、在定价上让利、在技术层面限制竞争对手——Anthropic 已经这么做了。

第二阵营的共同点：核心能力掌握在别人手里。Cursor 今天用 Claude 写出的代码很好，但如果明天 Anthropic 提价 50%，或者限制 Cursor 只能用中端模型呢？

历史上"平台方下场做产品"的结局高度一致：

- 微软做 Teams → Slack 增长预期崩塌，被 Salesforce 接盘
- Google 做 Chrome → Firefox 市场份额从 30% 跌到不足 3%
- 苹果做 Apple Music → 第三方音乐 App 几乎全退出 iOS

**我的判断：没有自研模型的 AI 编码工具，窗口期只有两到三年。** 要么在窗口期内建立足够强的用户粘性和技术壁垒，要么被模型方边缘化。

Cursor 目前的策略是"多模型支持"——同时接入 Claude、GPT、Gemini，不绑死一家。方向是对的，但不够。当每一家模型方都在做自己的编码工具时，"多模型支持"意味着你在多个平台方的战场上同时作战。

---

## 赛道格局：谁能活过洗牌期

直接给判断：

**GitHub Copilot** — 靠微软分发优势（VS Code + GitHub），市占率最高（约 42%）。但产品体验不是最好的，更像"默认选项"而不是"最佳选项"。微软不需要 Copilot 赚钱，它只需要用 Copilot 卖 Azure。

**Cursor** — 目前体验最好的 AI IDE，开发者口碑最强。但没有自研模型，命脉在别人手里。我给它的独立运营窗口期判断是两年。它是最有可能被收购的标的——好 IDE + 忠诚用户群，对任何模型方都有吸引力。

**Claude Code** — Anthropic 的亲儿子，模型优势明显，企业渗透加速。最大风险不是竞品，是"伪开放"策略引发开发者反弹。

**OpenAI Codex** — 云端异步模式，和 Claude Code 本地即时执行形成差异化。推出时间晚，免费策略拉用户，但长期商业模式待验证。

**Devin** — 全托管，"把任务扔给远程队友"。差异化最大，天花板也最明显——开发者不信任完全黑盒的代码生成。

**我的判断：两年后这个赛道会收敛到两三家。** 有模型的（Anthropic + OpenAI）占主导，没模型的要么找到垂直场景，要么被收购。

---

## 所以这跟你有什么关系

**如果你是开发者：**
现在值得同时试用 Claude Code 和 Cursor，体验"代理式"和"IDE 式"两种工作方式的差异。但不要把工作流完全绑死在一个工具上——这个赛道的变化速度意味着今天的赢家明天可能改规则。特别注意 token 消耗，Claude Code 的实际使用成本比订阅价格高得多。

**如果你做产品或创业：**
纯工具层的机会窗口正在关闭。但有两个方向有空间：(1) 垂直场景的 AI 编码——不是通用编程，而是特定行业（金融、医疗、嵌入式）的代码生成；(2) 围绕 AI 编码的基础设施——代码审查、安全扫描、测试生成这些"模型方不会做但企业必须有"的环节。

**如果你是投资人或分析师：**
AI 编码赛道最大的 alpha 不在工具层，在模型层。评估 Cursor、Windsurf 这类公司时，核心问题不是"产品好不好用"，而是"如果模型方断供或提价，它们还能活几年"。关注谁在建立独立于模型的技术壁垒——那才是护城河。

---

## 信息来源

- Anthropic — Claude Code 官方文档及产品页
- Anthropic — Claude Opus 4.6 发布公告
- Anthropic — Series G 融资公告（380 亿美元估值）
- VentureBeat — Anthropic Cracks Down on Unauthorized Claude Usage by Third-Party Harnesses
- ByteIota — Claude Code Banned Developer for Scaffolding
- The Register — Claude Devs Complain About Usage Limits
- WebProNews — Claude Code's Hidden Cost Problem
- Sacra — Anthropic Revenue and Valuation Data
- AI Tool Discovery — Claude Code Reddit Community Research
- Faros AI — Best AI Coding Agents 2026
- Builder.io — Devin vs Claude Code
- Northflank — Claude Code vs OpenAI Codex
