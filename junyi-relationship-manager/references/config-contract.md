# 私人配置契约

默认配置位置：`~/.config/junyi-skills/relationship-manager.json`。也可通过 `RELATIONSHIP_MANAGER_CONFIG` 指定其他绝对路径。

```json
{
  "vault_root": "/path/to/vault",
  "external_people_dir": "/path/to/people",
  "candidate_inbox": "/path/to/candidate-inbox.md",
  "person_card_standard": "/path/to/person-card-standard.md",
  "person_card_check": "/path/to/person-card-check.py",
  "source_chain_check": "/path/to/source-chain-check.py",
  "family_routes": {
    "canonical-person-id": "/path/to/family-card.md"
  },
  "authorization": {
    "passive_local_write": false,
    "confirmation_ref": ""
  },
  "collaboration_mirror": {
    "enabled": false,
    "provider": "",
    "app_token": "",
    "table_id": ""
  }
}
```

## 必填字段

- `vault_root`
- `external_people_dir`
- `candidate_inbox`
- `person_card_standard`
- `person_card_check`
- `source_chain_check`
- `family_routes`
- `authorization.passive_local_write`
- `authorization.confirmation_ref`

路径必须为绝对路径，且人物卡目录、候选收件箱和人物卡规范必须位于 `vault_root` 内。检查脚本可以位于 Vault 内或受控本机脚本目录。

## 授权语义

- 用户在当前请求中明确要求更新某位人物资料时，调用规划器传 `--current-request-authorized`。
- 被动蒸馏自动写入只有在 `passive_local_write=true` 且 `confirmation_ref` 非空时才允许。
- 缺少任一条件时，已有卡也只生成 `preview_only`。
- 该配置不授权新建人物卡、平台镜像、联系他人、资源撮合或公开发布。

## 镜像与凭据

`collaboration_mirror` 只保存目标标识和开关，不保存 tenant secret、app secret、访问令牌、Cookie 或用户令牌。即使 `enabled=true`，实际镜像仍需要当前动作的单独授权和远端回读。
