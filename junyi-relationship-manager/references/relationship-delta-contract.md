# 关系增量包契约

在录音、会议、教练对话、答疑会、课程或活动蒸馏已经完成原始材料归档后使用。人物卡语义、结构和会前回看格式以私人配置指向的当前人物卡维护规范为准。

## 输入字段

每位真实互动者零个或一个包；同一人同场有多个独立事件时可以拆包。

```yaml
person: 规范姓名或待确认称呼
date: YYYY-MM-DD
scene: 发生场景
actual_presence: true|false|uncertain
interaction_level: 普通触点|重要互动|关系转折或修复|仅同场
what_happened: 可复核事实
person_explicit_expression: 可空
junyi_explicit_expression: 可空
significant_goodwill: 可空
explicit_commitment: 可空
request_or_boundary: 可空
milestone_candidate: 可空
source: 已归档的本地稳定来源路径或链接
content_ownership: TA亲口说的|客观发生的事|君一观察|AI猜的
evidence_status: 已确认|待回查|待确认
sensitivity: 一般|敏感|高敏
commercial_signal_candidate: 可空（仅作回执提醒候选，绝不自动改写人物卡顶层商业跟进状态）
```

> 兼容说明：历史增量包中的 `TA明确表达|观察事实|君一观察|AI候选` 与 `TA亲口说的|客观发生的事|君一观察|AI猜的` 一一对应；新生成增量包统一使用新版四层称谓。

## 生成约束

- 先列事件的真实参与者，再做姓名归一。仅被提及、转述、标题命中或 `actual_presence=false` 不算互动。
- 普通同场且没有实质互动时不生成包。
- 建档、语料录入、改名、格式迁移、并卡和检查器运行是资料管理动作，不生成关系增量包。
- `person_explicit_expression` 只放对方本人当时的清楚表达。
- `junyi_explicit_expression` 只放君一在来源中已经自然明确说出的感受、意义、期待或愿望，内容归属固定为 `君一观察`。
- 善意必须同时满足专属性、额外性、成本感；承诺必须是君一明确答应。
- `source` 必须是已经归档的稳定来源。只有临时文件或会话上下文时停止自动写入。
- 高敏内容只保留最小摘要与来源，不复制长原话。

## 写入决策

- 已有卡：满足来源与授权门禁后，写有证据的最小客观增量。
- 顶层双标签保护：增量包写入绝不自动升级或改写 frontmatter 中的 `亲密度` 与 `商业跟进状态`（5 选 1：`无商业需求|在谈商机A|在谈商机B|在谈商机C|已成交老客`）。若录音或会议出现新的询价、商机推进或成交信号，只在完成回执中提出状态更新建议供君一确认。
- 新人物或身份不明：进入候选收件箱，不自动建卡、不写平台镜像。
- AI 猜的（AI 候选）：不写人物卡事实字段，只在当次汇报中列候选。
- 去重键：`person + date + scene + what_happened + source`。
- 命中既有记录时只补缺失字段或更新明确承诺状态。

## 完成回执

向调用方的技术账本返回生成包数、实际写卡人数、幂等跳过、候选收件箱新增、逐人跳过原因、人物卡结构与来源链检查、平台镜像成功／失败／未尝试。面向君一的回答先讲具体互动、状态变化和下一步，遵守 SKILL.md 的完成回执；周度模式另读 weekly-review.md。
