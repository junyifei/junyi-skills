# 君一的 AI 协作 Skills

**Junyi’s AI Collaboration Skills —— 让 AI 记住你是谁、说你自己的话、替你干真活**

很多时候 AI 用起来像玩具，卡在三件事上：
1. **每次聊天都失忆**：没有本地工作台，天天从零交代背景；
2. **写出来的字一股 AI 味**：满屏“不是…而是…”和导师说教腔，发不出去；
3. **长录音和资料越攒越厚**：几万字妙记翻不动，AI 摘要又把关键细节全抹平了。

这组开源 Skills 来自我在一人公司、企业 AI 落地与家庭成长中的真实日用工作流，自带确定性 Python 校验脚本，兼容支持本地文件与命令行的 AI 助手（Claude Code、Codex CLI、OpenClaw 等）。

> 完整背景与在线介绍：[junyiainative.com/skills.html](https://junyiainative.com/skills.html)

[![Release](https://img.shields.io/github/v/release/junyifei/junyi-skills?style=flat-square&label=release)](https://github.com/junyifei/junyi-skills/releases)
[![Practical Skills](https://img.shields.io/badge/practical_skills-25-2563EB.svg?style=flat-square)](skill-index.json)
[![License](https://img.shields.io/badge/license-CC_BY--NC_4.0-16A34A.svg?style=flat-square)](LICENSE)

当前公开版：**1.13.0** · 正式入口与 Skills：**26 个**（干活的实用 Skill 25 个 + 「君一 Skills 导航」1 个）

[四大免预建配置王牌](#四大免预建配置王牌最推荐先试这-4-个) · [直观效果对比](#直观效果对比纯合成脱敏示例) · [30 秒安装试跑](#30-秒安装试跑) · [全部 25 个实用 Skills 目录](#全部-24-个实用-skills-按用途分类) · [许可与共创](#原创许可与作者)

---

## 四大免预建配置王牌（最推荐先试这 4 个）

不需要提前手写复杂的配置文件，拿你手头现成的材料就能立刻跑出结果：

| 王牌能力 | Skill 入口 | 你丢进去什么 | 直接拿到什么 |
|---|---|---|---|
| **① 提取个人表达 DNA + 去 AI 味写作** | [`junyi-expression-dna`](junyi-expression-dna/SKILL.md)<br>[`junyi-moments-writer`](junyi-moments-writer/SKILL.md)<br>[`wechat-article-writer`](wechat-article-writer/SKILL.md) | 几条本人满意的旧帖/旧文或访谈逐字稿 + 本次真实素材 | 六维《个人表达说明书》+ 过读者收获门与确定性快检的朋友圈/公众号成稿 |
| **② 日常长录音高信噪比蒸馏** | [`junyi-content-distiller`](junyi-content-distiller/SKILL.md) | 几千到几万字的录音逐字稿、日记或聊天记录 | 自动分块隔离防爆上下文，浓缩为每日上限 20 条的 3 分钟精华索引，凭精确时间戳回查原文 |
| **③ 泼冷水（反谄媚魔鬼代言人）** | [`junyi-po-leng-shui`](junyi-po-leng-shui/SKILL.md) | 你的产品定价、技术方案、创业点子或文章初稿 | 零情绪价值哄人，直接挑出最致命的 1–3 个隐含假设漏洞，拆分事实硬伤与偏好问题 |
| **④ 个人 AI 工作台轻量开通** | [`junyi-workbench-starter`](junyi-workbench-starter/SKILL.md) | 一个空白文件夹 + 回答 3 个大白话问题（体验目标约 10–15 分钟） | 排他创建 `USER.md` + `CLAUDE.md`/`AGENTS.md` + `00｜工作台入口.md` + 最小目录 + 首个真实项目 `README.md`，新开窗口跨会话不失忆 |

> **运行环境与权限说明**：纯对话类（如 `junyi-po-leng-shui`、`junyi-expression-dna`）只需可加载 `SKILL.md` 的 AI 助手；涉及分块合并、确定性快检与工作台文件初始化的脚本需要本地 Python 3.10+ 与本地文件读写权限（`junyi-ai-weekly-review` 需 Node.js）。所有脚本只操作本地指定路径，不联网外传私人数据。

---

## 直观效果对比（纯合成脱敏示例）

以下是用同一段虚构日常录音片段生成朋友圈的对比（纯合成脱敏演示，不含真实人物信息）：

| 普通提示词直接让 AI 写 | `junyi-expression-dna` + `junyi-moments-writer`（含快检脚本拦截） |
|---|---|
| ❌ *“今天跟一位做餐饮的朋友深聊了两个小时，让我感触很深。很多人不懂一个底层逻辑：AI 转型不是工具升级，而是认知重构！我们把 SOP 落盘到 Markdown 里，省了不少 Token。送给各位老板三句话：第一，拥抱变化……”*<br>（命中说教腔、对举套话、内部技术黑话） | ✅ *“下午陪一位开连锁店的朋友理店长交接的事。<br><br>聊到一半发现，大家其实卡在同一个地方：老店长全凭经验盯店，新店长来了根本接不住。<br><br>现场花半小时，把老店长每天巡店最看重的三件事列成一张直白清单，再交给 AI 做日常核对，一下子就顺了。<br><br>工具换得再快，先把做事的标准理清楚，才真正省心。”* |

---

## 30 秒安装试跑

打开你平时用的本地 AI 助手（如 Claude Code、Codex），直接复制下面任意一句话发给它：

**1. 想从零搭起一套记住你是谁的本地 AI 工作台**：
```text
请帮我从 GitHub 仓库 junyifei/junyi-skills 安装 junyi-workbench-starter，然后带我在一个新建空白文件夹里初始化我的个人 AI 工作台。
```

**2. 想提取自己的写作风格，写出没有 AI 味的朋友圈或公众号**：
```text
请帮我从 GitHub 仓库 junyifei/junyi-skills 安装 junyi-expression-dna、junyi-moments-writer 和 wechat-article-writer，装好后告诉我需要发给你哪几篇旧帖来提取我的表达说明书。
```

**3. 想把几万字长录音浓缩成 3 分钟读完的高信噪比索引**：
```text
请帮我从 GitHub 仓库 junyifei/junyi-skills 安装 junyi-content-distiller，装好后帮我蒸馏手头这份录音逐字稿。
```

**4. 不确定该装哪一个，让总导航帮你选最短路径**：
```text
我现在有个问题想解决：……。请查看君一的 GitHub 仓库 junyifei/junyi-skills，帮我挑出最合适的那一个 skill 装上。
```

<details>
<summary>习惯命令行精确安装？点这里展开</summary>

使用 `skills` CLI 安装单个或全部 Skill：

```bash
# 安装单个 Skill（把 <SKILL> 换成对应目录名，如 junyi-workbench-starter）
npx -y skills add junyifei/junyi-skills --skill <SKILL>

# 只查看列表不安装
npx -y skills add junyifei/junyi-skills --list

# 全部安装
npx -y skills add junyifei/junyi-skills -g --all
```

安装说明与各客户端目录差异详见[兼容性与安装说明](guide/COMPATIBILITY.md)；想手动参考完整工作台控制文件骨架也可直接阅读[一人公司 AI 工作台协作总则与目录模板](guide/ONE-PERSON-AI-WORKBENCH-TEMPLATE.md)。
</details>

---

## 全部 25 个实用 Skills 按用途分类

不知道从哪里开始时，调用总导航 [`junyi`](junyi/SKILL.md)（`$junyi`），它只挑选当前最需要的一个 Skill 或最短路径，不会把 25 个实用 Skill 全部运行一遍。完整输入输出对照见[全部 25 个 Skill 用户目录](guide/SKILL-CATALOG.md)，机器可读索引见 [`skill-index.json`](skill-index.json)。

### ① 信息与经验蒸馏（4 个）

| 什么时候使用 | 使用入口 | 会得到什么 |
|---|---|---|
| 自己的全天录音、日记或日常对话很多，想提炼 3 分钟读完的精华索引 | [`junyi-content-distiller`](junyi-content-distiller/SKILL.md) | 每日上限 20 条的高信噪比索引、核心事件、情绪地图与待办，凭时间戳回查原文 |
| 听了别人的课程、直播、分享会或读完书与文章，想真正学成自己的 | [`junyi-learning-distiller`](junyi-learning-distiller/SKILL.md) | 来源主张、自己的话复述、适用迁移边界和可验证的小实验 |
| 想把这一周和各个 AI 助手干活聊天的本地记录，复盘成周报与素材 | [`junyi-ai-weekly-review`](junyi-ai-weekly-review/SKILL.md) | 本地抓取清洗脱敏，生成《本周记录》与《本周内容素材》（需 Node.js） |
| 想从过往原帖或访谈录音反推自己的表达习惯，彻底去 AI 味 | [`junyi-expression-dna`](junyi-expression-dna/SKILL.md) | 书面原作六维拆解 / 访谈口语表达参考，输出带原文依据的《个人表达说明书》与写作参考卡 |

### ② 内容创作与个人品牌（5 个）

| 什么时候使用 | 使用入口 | 会得到什么 |
|---|---|---|
| 想把当日录音、蒸馏索引或生活片段趁热写成像本人的微信朋友圈 | [`junyi-moments-writer`](junyi-moments-writer/SKILL.md) | 回源抽事件卡 + 读者收获门 + 日常/商业双轨四护栏 + 去 AI 味确定性快检 |
| 想写微信公众号贴图短文/长文，或把现稿按模板排成微信 HTML | [`wechat-article-writer`](wechat-article-writer/SKILL.md) | 支持长期配置或本轮直贴完整旧文试跑，先试写 300–500 字确认语气再展开全文，支持微信 HTML 安全渲染 |
| 经历和想法很多，但别人记不住你是谁、不知道为什么找你付费 | [`junyi-positioning`](junyi-positioning/SKILL.md) | 轻量定位卡、定位诊断，或证据型《IP 战略书》与选题反向校验 |
| 需要系统寻找、核验与分层小红书对标账号 | [`junyi-xhs-benchmark`](junyi-xhs-benchmark/SKILL.md) | 候选池、核验依据、分层评分与明确借鉴边界 |
| 已有定位与真实素材，想和编码 Agent 一步步搭出个人官网 | [`junyi-personal-website`](junyi-personal-website/SKILL.md) | 原创、响应式、可验证、可部署上线的网站 |

### ③ 个人工作台与深度思考（6 个）

| 什么时候使用 | 使用入口 | 会得到什么 |
|---|---|---|
| 想在空白目录快速搭起一套跨窗口记住你的个人 AI 工作台 | [`junyi-workbench-starter`](junyi-workbench-starter/SKILL.md) | 3 个大白话问题排他生成 `USER.md`、`CLAUDE.md`、`AGENTS.md`、`00｜工作台入口.md`、最小目录与首个真实项目 `README.md` |
| 已有非空 Obsidian 需要做只读体检重整、纯目录设计或日常归档 | [`junyi-vault`](junyi-vault/SKILL.md) | 目录扫描体检、最小重整方案或带预览确认的安全归档（不动现有系统控制文件） |
| 超长文档（含飞书、Word、PDF）需要转成结构化 Markdown 分块入库 | [`junyi-doc-reader`](junyi-doc-reader/SKILL.md) | 结构化 Markdown、分块索引和归档结果 |
| 有模糊感受、两难纠结或创作前想找回思考过程 | [`junyi-deep-dialogue`](junyi-deep-dialogue/SKILL.md) | 一次一问自我探索（100% 原话觉知日记）或创作访谈（思考过程回放 + 六问交接） |
| 已有方案、定价或文稿，明确希望有人挑刺、揭穿自欺 | [`junyi-po-leng-shui`](junyi-po-leng-shui/SKILL.md) | 显式触发的反谄媚审查：最致命漏洞、事实硬伤与偏好问题分堆 |
| 想用心记住每一个重要的人与承诺，见面之前快速回看 | [`junyi-relationship-manager`](junyi-relationship-manager/SKILL.md) | 支持同名消歧的本地人物档案、只读会前回看、承诺提醒与资源撮合；进阶可接飞书三表 |

### ④ 孩子成长与家庭支持（家庭成长 Agent 子系统 · 10 个）

这套子系统持续服务同一个家庭：陪伴、沟通与最终教育判断始终由父母完成，不做医学或心理诊断，也不把孩子当作内容素材。

| 什么时候使用 | 最短路径 | 会得到什么 |
|---|---|---|
| 攒了孩子的日常录音、测评原单与老师反馈，想做一次去父母滤镜的天赋评估与亲子合盘 | [`junyi-child-talent-profiler`](junyi-child-talent-profiler/SKILL.md) | 净值减法剥离大人脚手架、加德纳八维×盖洛普五线索 4 圈星图、一家三口合盘、五年预判与原话防伪核查脚本 |
| 只想记录并理解孩子的一个真实日常片段 | [`junyi-growth-spark-recorder`](junyi-growth-spark-recorder/SKILL.md) | 事实记录、发展观察与家长思维模型复盘（分析与保存分开授权） |
| 第一次让家庭成长 Agent 系统了解 0–12 岁孩子 | [`junyi-child-annual-intake`](junyi-child-annual-intake/SKILL.md) → 按月龄进入 [`junyi-infant-annual-plan`](junyi-infant-annual-plan/SKILL.md) / [`junyi-preschool-annual-plan`](junyi-preschool-annual-plan/SKILL.md) / [`junyi-school-age-annual-plan`](junyi-school-age-annual-plan/SKILL.md) 之一 | `intake.json`、证据地图和可追溯的全年成长底座 |
| 已有全年底座，要更新未来 90 天行动指南 | [`junyi-child-quarterly-intake`](junyi-child-quarterly-intake/SKILL.md) → 按月龄进入 [`junyi-infant-quarterly-plan`](junyi-infant-quarterly-plan/SKILL.md) / [`junyi-preschool-quarterly-plan`](junyi-preschool-quarterly-plan/SKILL.md) / [`junyi-school-age-quarterly-plan`](junyi-school-age-quarterly-plan/SKILL.md) 之一 | 本季近况校验与低负担、家长可执行的季度行动计划 |

---

## 继续使用与共创

| 你想继续做什么 | 入口 |
|---|---|
| 立即挑一个开始试用 | [回到 30 秒安装试跑](#30-秒安装试跑) |
| 报告安装或 Skill 问题 | [提交可公开复现的问题](https://github.com/junyifei/junyi-skills/issues/new?template=problem.yml) |
| 告诉我哪里有效、哪里踩坑、你怎样改得更顺手 | [提交脱敏使用反馈](https://github.com/junyifei/junyi-skills/issues/new?template=usage-feedback.yml) |

公开 Issue 请勿提交客户资料、孩子身份、业务隐私或账号凭据；安全问题请先阅读 [`SECURITY.md`](SECURITY.md)。

## 原创、许可与作者

本仓库由君一基于自己的真实工作流、课程与项目实践独立沉淀，采用 [CC BY-NC 4.0](LICENSE) 协议分享：欢迎自由使用、修改和再分发（非商业用途请保留署名“君一”；商业使用请先联系授权）。权利说明见 [`RIGHTS.md`](RIGHTS.md)。

**费君一｜享育心塾创始人｜企业 AI 转型与落地顾问**
- 个人官网与全部 Skills 介绍：[junyiainative.com](https://junyiainative.com)
- 免费公开知识库：[打开即读](https://ask.feishu.cn/shared-space/7664065199162264514)
