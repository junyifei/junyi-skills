# 全部 Skill 用户目录

这不是技术文件清单，而是按用户任务整理的选择页。每一行回答：什么时候使用、需要准备什么、会得到什么。若仍无法判断，从 `$junyi` 开始。

## 君一 Skills 导航

| 我现在的情况 | 使用入口 | 准备什么 | 会得到什么 |
|---|---|---|---|
| 不知道该用哪个 Skill，或任务可能需要一条短链 | [`junyi`](../junyi/SKILL.md) | 当前目标、已有材料、不能违反的边界 | 一个入口、关键缺口与下一步 |

## 理解孩子，支持成长

这条路径用来搭建和持续更新一个长期服务于自己家庭的家庭成长 Agent。它是超级个人 AI 工作台在孩子成长与家庭教育领域的一个子系统，按“全年知识底座 → 季度行动 → 日常真实记录 → 复盘与更正”工作。全年底座优先给 Agent 长期读取，季度计划优先给父母和孩子进入真实生活。

| 类型 | 核心任务 | 使用时机 |
|---|---|---|
| 全年知识底座 | 帮助 Agent 建立对孩子、家庭目标、资源、关系和长期方向的首次系统理解 | 第一次搭建，或整体情况发生重大变化时 |
| 季度行动指南 | 把全年方向和最近新证据转成未来 90 天的聚焦、最低版本和复盘信号 | 已有全年底座，准备进入下一季度时 |

### 记录一个成长片段

| 我现在想完成什么 | 使用入口 | 准备什么 | 会得到什么 |
|---|---|---|---|
| 记录孩子的一个具体片段，并理解为什么有效 | [`junyi-growth-spark-recorder`](../junyi-growth-spark-recorder/SKILL.md) | 发生了什么、谁在场、孩子怎样回应 | 事件记录、发展观察和家长思维模型复盘 |
| 基于跨期原始证据做儿童去父母滤镜的天赋评估与一家三口亲子合盘 | [`junyi-child-talent-profiler`](../junyi-child-talent-profiler/SKILL.md) | 原始对话录音逐字稿、学校官方测评原单或家校沟通记录（无录音时按追问补充具体事实） | 剥离大人脚手架的天赋优势与卡点全景报告、亲子合盘搭配指南、五年战略预判及交互展示 HTML |

### 第一次建立家庭成长 Agent 的全年知识底座

先采集资料，再按计划日期完整月龄进入一个报告 Skill；三个年龄报告 Skill 不混用。

| 年龄与任务 | 使用入口 | 准备什么 | 会得到什么 |
|---|---|---|---|
| 0—12 岁首次采集、导入、补充或审核资料 | [`junyi-child-annual-intake`](../junyi-child-annual-intake/SKILL.md) | 计划日期、孩子基本情况与年龄信息、家庭观察；按需要补孩子或教师视角 | `intake.json`、证据地图、完整度和唯一年龄路由 |
| 计划日 0—35 月龄，资料已通过校验 | [`junyi-infant-annual-plan`](../junyi-infant-annual-plan/SKILL.md) | `plan_track=infant` 的有效资料包 | 婴幼儿全年判断底座、首轮实验和四季度路线图 |
| 计划日 36—71 月龄，资料已通过校验 | [`junyi-preschool-annual-plan`](../junyi-preschool-annual-plan/SKILL.md) | `plan_track=preschool` 的有效资料包 | 学前全年判断底座、首轮实验和四季度路线图 |
| 计划日 72—144 月龄，资料已通过校验 | [`junyi-school-age-annual-plan`](../junyi-school-age-annual-plan/SKILL.md) | `plan_track=school-age` 的有效资料包和孩子视角 | 学龄全年判断底座、共同行动实验和四季度路线图 |

### 更新未来 90 天

季度行动指南需要兼容的全年 `intake.json`、完整全年规划和状态为 `ready` 的本季更新。没有持续记录时可以填写适龄季度问卷。

| 年龄与任务 | 使用入口 | 准备什么 | 会得到什么 |
|---|---|---|---|
| 导入本季记录、填写季度问卷或检查资料状态 | [`junyi-child-quarterly-intake`](../junyi-child-quarterly-intake/SKILL.md) | 全年底座、本季新资料或问卷、上季结果 | `quarterly-update.md`、资料状态、补问或观察方案 |
| 季度开始日 0—35 月龄，资料为 `ready` | [`junyi-infant-quarterly-plan`](../junyi-infant-quarterly-plan/SKILL.md) | 全年底座与本季更新 | 观察线、环境提供、互动话术和复盘信号 |
| 季度开始日 36—71 月龄，资料为 `ready` | [`junyi-preschool-quarterly-plan`](../junyi-preschool-quarterly-plan/SKILL.md) | 全年底座与本季更新 | 聚焦方向、自然维持方向和游戏化支持 |
| 季度开始日 72—144 月龄，资料为 `ready` | [`junyi-school-age-quarterly-plan`](../junyi-school-age-quarterly-plan/SKILL.md) | 全年底座、本季更新与孩子表达 | 主攻、维持、最多四个每周行动和最低版本 |

这些 Skill 不做医学心理诊断、发育筛查、学习类型测评或结果预测，也不替代合格专业人员。

## 理解自己，形成判断

| 我现在想完成什么 | 使用入口 | 准备什么 | 会得到什么 |
|---|---|---|---|
| 把课程、文章、书或访谈真正学会 | [`junyi-learning-distiller`](../junyi-learning-distiller/SKILL.md) | 外部材料与想解决的学习问题 | 来源主张、自己的理解、迁移边界和行动实验 |
| 转换、分块、索引或归档大文档 | [`junyi-doc-reader`](../junyi-doc-reader/SKILL.md) | Word、PDF、TXT、Markdown 或支持的云文档 | 结构化 Markdown、分块索引和归档结果 |
| 在新建或空白文件夹快速初始化个人 AI 工作台 | [`junyi-workbench-starter`](../junyi-workbench-starter/SKILL.md) | 一个新建或空白目录，以及对 3 个大白话问题的简短回答 | 排他创建 `USER.md`、`CLAUDE.md`、`AGENTS.md`、`00｜工作台入口.md`、3–6 个顶层目录与首个真实项目 `README.md` |
| 已有非空知识库需要体检重整、只做分类设计或归档笔记 | [`junyi-vault`](../junyi-vault/SKILL.md) | 2 项长期责任／检索回答、3 个真实材料示例、隐私选答及现有目录 | 默认功能骨架上有限调整的文件夹方案、归档预览或旧库诊断 |
| 通过追问想清楚体验、情绪、矛盾或选择 | [`junyi-deep-dialogue`](../junyi-deep-dialogue/SKILL.md) | 一个真实问题和愿意回答的当前体验 | 逐层追问、自己的判断和可选觉知记录 |
| 明确要求挑刺、找漏洞或做魔鬼代言人评审 | [`junyi-po-leng-shui`](../junyi-po-leng-shui/SKILL.md) | 已有方案、决定或文稿，以及希望挑战的位置 | 关键漏洞、反证、失败风险和优先修改项 |
| 记住每一个重要的人、管理黄金 6 栏客户与关系档案，兑现承诺并做会前回看 | [`junyi-relationship-manager`](../junyi-relationship-manager/SKILL.md) | 你和某人的交流片段、录音／会议蒸馏记录、明确事实与承诺；首次在 Git 项目中使用时需确认私人保存路径 | 黄金 6 栏人物卡（顶层并排管理亲密度与商业跟进状态，统一四层内容归属）、只读会前回看、跟进提醒与可选飞书三表双写 |
| 复盘这一周和各个 AI 的协作，沉淀方法和素材 | [`junyi-ai-weekly-review`](../junyi-ai-weekly-review/SKILL.md) | 各 AI 工具的本地对话记录（需 Node.js 环境） | 本地采集并生成《本周记录》与《本周内容素材》；云端模型处理前会告知并确认 |

## 沉淀经验，长成事业

| 我现在想完成什么 | 使用入口 | 准备什么 | 会得到什么 |
|---|---|---|---|
| 把录音、日记或聊天记录提炼成 3 分钟读完的高信噪比素材索引 | [`junyi-content-distiller`](../junyi-content-distiller/SKILL.md) | 原始记录；有条件时提供说话人和时间戳 | 严控 15–20 条的高信噪比索引、事件、情绪、原则与待办，凭时间戳回查原文 |
| 从访谈录音、朋友圈或公众号原文提取个人表达 DNA | [`junyi-expression-dna`](../junyi-expression-dna/SKILL.md) | 指定作者的访谈逐字稿、自然讲话、旧文章或朋友圈原文/截图 | 按六维整理的《个人表达说明书（候选）》与可直接喂给写作 Skill 的参考卡 |
| 把真实素材、观点或草稿写成微信公众号贴图短文/长文，或按模板排成微信 HTML | [`wechat-article-writer`](../wechat-article-writer/SKILL.md) | 真实素材或草稿；长期作者配置，或本轮直接提供至少 1 篇本人原创完整旧文作为风格参考 | 先试写确认再展开的公众号正文、标题与配图规划、以及按模板渲染的微信 HTML |
| 把当日录音、蒸馏索引或真实素材趁热写成微信朋友圈 | [`junyi-moments-writer`](../junyi-moments-writer/SKILL.md) | 原始逐字稿/蒸馏索引或单条素材；可选个人表达说明书与 1–2 条同型本人旧帖 | 过读者收获门与商业四护栏的朋友圈正文、来源索引与去 AI 味确定性快检 |
| 先沉淀候选定位卡，或建立、审核、迭代个人 IP 战略 | [`junyi-positioning`](../junyi-positioning/SKILL.md) | 已有访谈或经历；完整模式再补用户证据、内容数据、产品与边界 | 候选定位卡、聚焦诊断，或定位决定、证据缺口、验证计划和完整《IP 战略书》 |
| 发现并核验小红书对标 | [`junyi-xhs-benchmark`](../junyi-xhs-benchmark/SKILL.md) | 定位、目标用户、内容与商业路径 | 候选池、核验、分层、评分、排除理由和使用建议 |
| 从定位与真实素材建立个人官网 | [`junyi-personal-website`](../junyi-personal-website/SKILL.md) | 定位、内容、证明、视觉偏好和部署边界 | 原创、响应式、可验收和可部署的网站 |

表达不是家庭教育的必修课，也不能把孩子当作内容素材。只有用户主动选择对外表达时，才进入这条路径。

## 怎样阅读 Skill 页面

每个链接打开的是给 Agent 执行的 `SKILL.md`，因此会比普通产品说明更严格。重点看四处：顶部 `description` 说明什么时候触发；正文开头说明职责；步骤说明 Agent 怎样工作；边界说明什么时候必须停机或把决定交还给人。

安装、调用语法与环境差异见[新手指南](START-HERE.md)和[兼容性说明](COMPATIBILITY.md)。版本与成熟度以根目录 [`skill-index.json`](../skill-index.json) 为准。
