# 创作者配置契约

同一个公开 Skill 通过外置配置适配不同创作者。配置属于使用者，不属于 Skill，也不应被复制回公开仓库。

## 最小配置

完整成稿前至少需要：

1. **author_identity**：作者身份、长期主题、专业与表达边界；
2. **audience**：核心读者、典型处境、默认知识水平；
3. **purpose_and_cta**：本次写作目的、允许的行动邀请与禁止承诺；
4. **privacy_and_publishing_rules**：人物、客户、儿童、健康、财务、业务数据和发布权限边界；
5. **authorized_samples**：至少 1 篇作者本人、明确授权、可读取的完整范文，并标注适用类型；
6. **source_materials**：本次允许读取的材料、文件或目录，以及不可读取范围；
7. **voice_rules**：语气、节奏、常用与禁用表达；可以从授权全文归纳，但不能只有“自然、真诚”等抽象形容词。

可选项：

- **writeback_hook**：发布后允许回写的目标、字段、授权方式和证据要求；
- **formatting_rules**：公众号小标题、摘要、图片说明和排版偏好；
- **layout_profile**：用于 `layout_only` 现稿排微信 HTML 模式的本地模板配置（详见下方契约与最小示例）；
- **reviewers**：需要本人或第三方最终确认的事项。

配置不要求固定格式。一个 Markdown 入口可以只链接现有事实源，不必复制正文；结构化配置可使用以上字段。

## 共用表达材料入口

普通写稿、编排写稿与局部改稿使用同一作者配置。先按本轮明确要求，再按工作区启动规则定位已登记入口；持续授权配置可直接读取，不把每次写稿都当作首次初始化。

入口负责依次提供：本次表达意图、原话和修改意见；唯一当前 DNA 运行卡；一至两篇适合本次表达方式的授权完整范文；少量相关的改稿前后文字及本人反馈。范文先匹配自我审视、经历回望、观点判断、方法教学等叙述方式，再结合受众、类型和领域，不仅按题材相同选取。历史对照仅读取配置指明的相关章节，保留认可范围，不据此搜索其他私人语料或升级候选。

已有材料在当前上下文完整可用时复用，内部记录真实来源与选择理由。没有适合的改稿对照时记录缺口，不为凑数阻断已有原稿的局部修改；完整成稿仍遵守下方最小配置与全文范本要求。四项读取完成只说明准备完成，不证明模仿效果。当前原稿中的事实、表达意图和修改范围仍优先。

## 授权范本登记

每篇范本至少记录：

```text
title:
source:
author_owned: yes/no
authorization: voice-reference/full-use/not-authorized
content_type: scene-insight/judgment/practice-record/phase-review/problem-method
article_format: image-post/longform
publication_status: published/private-draft
privacy_notes:
```

只有 `author_owned: yes` 且授权至少为 `voice-reference` 的完整范文，才算语感范本。摘要、风格报告、片段、第三方文章和模型生成样稿均不能替代。

旧范本若仍使用工具／角度／余韵／系统／人物／专论／实录，可以兼容读取，但只有工具、角度、余韵可分别明确迁为 `problem-method`、`judgment`、`scene-insight`。其余旧值须按文章承诺与材料重新确认，不能静默迁移。旧 `special_form=short` 改为 `article_format=image-post`；`content_depth` 不进入新路由。

本轮指定了具体范本、篇名或文档区段时，授权只覆盖该对象。若无法精确定位，必须报告缺失并按初始化或非个性化范围继续；不得用同一文件、同一目录、同一作者或同一语料库中的其他文章替代，也不得把“读过其他文章”说成完成了指定范本校准。

`voice-reference` 只授权模型观察句长、停顿、叙事距离、情绪温度、具体颗粒度、留白和收尾方式，不授权把范本中的观点、比喻、金句、第一人称心理、经历、CTA 或内容性短语迁移到新稿。`full-use` 也只表示可以在本次明确范围内引用或重组，仍需逐项保留来源并遵守隐私边界。

## 读取顺序

1. 本次对话中的明确要求、授权和更正；
2. 本次工作区内明确生效的规则及其登记的持续授权作者配置入口；
3. 指定的作者定位、读者、语感、范本和发布规则；
4. 其他仅供参考的材料。

高低层级冲突时按高层级执行，说明冲突，不自行平均。

## 初始化模式

缺少任一最小配置，或没有至少一篇授权全文范本时：

- 不生成完整文章；
- 不声称模仿作者风格；
- 不扫描其他目录寻找资料；
- 可完成素材盘点、事实分类、关键问题、内容锁定草案和可选大纲；
- 输出缺口及最小补齐方式，等待使用者提供或授权。

即使使用者说“先随便写一篇”，也只能在其明确同意“这不是个性化成稿、仅为结构占位稿”后提供带占位符的结构演示；不得把它标成可发布完整文章。

## 安全边界

- 路径必须来自本轮授权或工作区规则；配置里出现一个路径，不代表整座知识库都获准搜索。
- 授权路径只用于内部定位；任何用户可见交付只显示安全的文档标题或来源标签，不回显绝对路径、用户目录、隐藏目录、临时目录或仓库检出位置。

## `layout_profile` 最小示例（`layout_only` 模式）

`scripts/render_author_layout.py` 仅接受**用户本人可信的本地 JSON 配置与同目录 HTML 模板**；输出的 `local-preview-only` 是发布状态标签，不构成浏览器沙箱。脚本会对 `--body-html` 与 `divider_html` 执行严格允许列表校验，拒绝脚本、事件属性、危险 URI 与纯分隔线空正文。

最小脱敏 `layout.json`：

```json
{
  "template": "template.html",
  "paragraph_style": "margin:0 0 18px;font-size:16px;line-height:1.8;color:#333333;",
  "strong_style": "font-weight:700;color:#111111;",
  "divider_html": "<hr style=\"border:none;border-top:1px solid #dddddd;margin:24px 0;\">"
}
```

同目录最小 `template.html`（必须恰好包含 `{{TITLE}}`、`{{PREVIEW_HINT}}`、`{{BODY_HTML}}` 各一次）：

```html
<!DOCTYPE html>
<html lang="zh-CN">
<head><meta charset="UTF-8"><title>{{TITLE}}</title></head>
<body style="max-width:680px;margin:0 auto;padding:24px;">
  <h1>{{TITLE}}</h1>
  <p style="color:#888;font-size:13px;">{{PREVIEW_HINT}}</p>
  <main>{{BODY_HTML}}</main>
</body>
</html>
```

运行示例：

```bash
python3 scripts/render_author_layout.py --profile layout.json --input article.md --output preview.html
```
- 不修改配置、范本或素材，除非使用者明确授权该写入动作。
- 不把私人路径、人物资料、客户材料、凭据和未授权范本带入公开输出。
- 范本只用于抽象语感和结构判断，不复制独特句子、未公开事实或可识别经历。
- 新稿的第一人称事实、动机、感受、判断和因果只能来自本次素材或作者本轮确认，不能由范本、常识或模型推断补齐。

## 审稿入口与长文确认

`review_entry` 可登记独立审稿 Skill ID 或授权路径，由作者环境解析。接收 full / check_only / voice_only / local_edit；缺少入口不虚报已审。完整长文按 sample-and-approval.md 先试写再经本人认可；公开包不硬编码私人 Skill 或 Obsidian 路径。
