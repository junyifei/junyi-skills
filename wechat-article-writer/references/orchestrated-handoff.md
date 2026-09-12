# 编排交接契约｜2.6

公开执行引擎只接收通用字段，不包含任何特定作者的私人路径、事实或战略正文。

## 输入

```yaml
handoff_version: "2.6"
workflow_mode: orchestrated_mode
task_stage: outline | draft | continue | local-edit | final-review | title-check | image-plan
requested_output: "本轮交付范围"
content_lock:
  lock_id: "必填"
  schema_version: "2.6"
  status: provisional | user-confirmed
  payload: {}
  ref: null
  sha256: null
authorized_samples: []
angle_status: candidate | confirmed_in_current_request | user-confirmed | waived_by_user_current_request
framework_status: candidate | confirmed_in_current_request | user-confirmed | waived_by_user_current_request
edit_scope:
  allowed: []
  locked: []
privacy_and_publishing_rules: []
unresolved_blockers: []
```

`payload` 与 `ref` 必须且只能有一个非空；使用 `ref` 时必须提供 SHA-256，且路径须在本轮授权范围内。handoff 顶层若重复 `content_job`、`content_type`、`domain_context`、`article_format`、`special_form` 或 `material_readiness`，直接拒绝。

`local-edit` 必须同时给出允许范围与冻结范围。任一确认状态为 `candidate`、存在未解决阻断项、锁定单材料状态为 `insufficient`，均不得进入完整正文。`partial` 只允许有限交付。

## 返回

```yaml
handoff_version: "2.6"
workflow_mode: orchestrated_mode | standalone_mode
result_status: blocked | outline-only | draft-candidate | review-complete | user-confirmation-required
content_type_used: "五类型之一"
article_format_used: image-post | longform
artifacts: []
actual_modules_loaded: []
content_lock_diff:
  passed: true | false
  changes: []
quality_gate_result:
  passed: true | false
  blockers: []
remaining_questions: []
publication_readiness: not-ready | ready-for-user-final-review
recommended_next_route: null | title-ranker | moments-writer | moments-sales | publishing-authorization | post-publication-review
```

执行引擎不得覆盖锁定单或把候选正文升级为作者终审。格式、类型或范围与锁定单冲突时返回 `blocked`。
