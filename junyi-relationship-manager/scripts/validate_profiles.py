#!/usr/bin/env python3
"""Validate junyi-relationship-manager v3 (Golden 6 Sections) Markdown profiles with stdlib only."""

from __future__ import annotations

import argparse
import json
import re
import sys
import tempfile
from collections import Counter
from dataclasses import dataclass
from datetime import date
from pathlib import Path


SCHEMA = "junyi-relationship/v3"
PERSON_ID = re.compile(r"^person_\d{8}_[a-z0-9]{8}$")
ALLOWED_STAGES = {"待确认", "认识", "熟悉", "信任", "深度", "核心"}
ALLOWED_COMMERCIAL_STATUS = {
    "待确认",
    "无商业需求",
    "在谈商机A",
    "在谈商机B",
    "在谈商机C",
    "已成交老客",
}
ALLOWED_SOURCES = {"unknown", "user_fact", "system_rule_new_contact"}
REQUIRED_FIELDS = {
    "schema_version",
    "person_id",
    "姓名",
    "身份标识",
    "身份标识来源",
    "圈层",
    "圈层来源",
    "亲密度",
    "亲密度来源",
    "商业跟进状态",
    "商业跟进状态来源",
    "关系阶段",
    "关系阶段来源",
    "下次跟进日",
    "最近更新",
}
GOLDEN6_ORDER = [
    "基本信息",
    "关系与商业现状",
    "TA 在乎什么与当前需求",
    "关键原话库",
    "互动时间线",
    "善意人情与待办承诺",
]
HEADING_PREFIX = re.compile(r"^(?:[1-6][.、\s]+|[①②③④⑤⑥]\s*)")
UNSAFE_FILENAME = re.compile(r"[/\\\x00-\x1f]")
DESIRE_WORDS = re.compile(r"希望|期待|想保持|想以后|愿望")
COMMITMENT_WORDS = re.compile(r"答应|承诺|约好|计划(?:在|于)|会在|要在|提醒我")


@dataclass
class Result:
    path: Path
    person_id: str | None
    errors: list[str]
    warnings: list[str]

    @property
    def valid(self) -> bool:
        return not self.errors

    def as_dict(self) -> dict[str, object]:
        return {
            "path": str(self.path),
            "person_id": self.person_id,
            "valid": self.valid,
            "errors": self.errors,
            "warnings": self.warnings,
        }


def parse_frontmatter(text: str) -> tuple[dict[str, str], str, list[str]]:
    errors: list[str] = []
    lines = text.splitlines()
    if not lines or lines[0] != "---":
        return {}, text, ["缺少开头 YAML frontmatter"]
    try:
        end = lines.index("---", 1)
    except ValueError:
        return {}, text, ["缺少结束 YAML 分隔线"]
    metadata: dict[str, str] = {}
    for number, line in enumerate(lines[1:end], 2):
        if not line.strip():
            continue
        if line.startswith((" ", "\t")) or ":" not in line:
            errors.append(f"第 {number} 行不是简单的 key: value")
            continue
        key, value = line.split(":", 1)
        key = key.strip()
        if key in metadata:
            errors.append(f"frontmatter 字段重复：{key}")
        metadata[key] = value.strip().strip("\"'")
    return metadata, "\n".join(lines[end + 1 :]), errors


def parse_closeness(raw: str | None) -> int | None | str:
    if raw in (None, "", "null", "待确认"):
        return None
    try:
        return int(raw)
    except ValueError:
        return "invalid"


def valid_iso_date(raw: str | None) -> bool:
    if not raw:
        return False
    try:
        date.fromisoformat(raw)
        return True
    except ValueError:
        return False


def normalize_heading(raw_heading: str) -> str:
    return HEADING_PREFIX.sub("", raw_heading.strip()).strip()


def extract_h2_sections(body: str) -> tuple[list[str], dict[str, str]]:
    matches = list(re.finditer(r"^##\s+(.+?)\s*$", body, flags=re.MULTILINE))
    names: list[str] = []
    content_map: dict[str, str] = {}
    for idx, match in enumerate(matches):
        norm = normalize_heading(match.group(1))
        names.append(norm)
        end = matches[idx + 1].start() if idx + 1 < len(matches) else len(body)
        content_map.setdefault(norm, body[match.end() : end].strip())
    return names, content_map


def validate_followup_semantics(section_text: str) -> list[str]:
    errors: list[str] = []
    status: str | None = None
    for raw_line in section_text.splitlines():
        line = raw_line.strip()
        if line.startswith("- 状态：") or line.startswith("- 状态:"):
            status = re.split(r"[：:]", line, maxsplit=1)[1].strip()
        elif (line.startswith("- 承诺原文：") or line.startswith("- 承诺原文:")) and status == "open":
            promise = re.split(r"[：:]", line, maxsplit=1)[1].strip()
            if DESIRE_WORDS.search(promise) and not COMMITMENT_WORDS.search(promise):
                errors.append("“希望/期待/想保持”属于关系意向，不能标为 open 待办承诺")
    return errors


def validate_quote_verification(quotes_text: str) -> list[str]:
    errors: list[str] = []
    cleaned = re.sub(r"<!--.*?-->", "", quotes_text, flags=re.DOTALL)
    for raw_line in cleaned.splitlines():
        line = raw_line.strip()
        if not line or line.startswith("- 暂无"):
            continue
        if re.search(r"speaker_unverified|说话人未核[验实]", line):
            errors.append("说话人未核验（speaker_unverified）的录音片段不得写入关键原话库")
            break
    return errors


def validate_file(path: Path) -> Result:
    errors: list[str] = []
    warnings: list[str] = []
    try:
        text = path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as exc:
        return Result(path, None, [f"无法读取 UTF-8 文件：{exc}"], [])

    if "\ufffd" in text:
        errors.append("文件包含 U+FFFD 乱码字符")

    metadata, body, parse_errors = parse_frontmatter(text)
    errors.extend(parse_errors)
    missing = sorted(REQUIRED_FIELDS - set(metadata))
    if missing:
        errors.append(f"缺少 frontmatter 字段：{', '.join(missing)}")

    schema = metadata.get("schema_version")
    if schema != SCHEMA:
        errors.append(f"schema_version 必须是 {SCHEMA}")

    person_id = metadata.get("person_id")
    if not person_id or not PERSON_ID.fullmatch(person_id):
        errors.append("person_id 必须符合 person_YYYYMMDD_8位小写字母数字")
    else:
        suffix = person_id.rsplit("_", 1)[-1]
        if not path.stem.endswith(f"--{suffix}"):
            errors.append(f"文件名必须以 --{suffix} 结尾")

    if UNSAFE_FILENAME.search(path.name) or ".." in path.name:
        errors.append("文件名包含不安全路径字符")
    if not metadata.get("姓名"):
        errors.append("姓名不能为空")
    if not metadata.get("身份标识"):
        errors.append("身份标识不能为空；未知时写待确认")

    for field in (
        "身份标识来源",
        "圈层来源",
        "亲密度来源",
        "商业跟进状态来源",
        "关系阶段来源",
    ):
        source = metadata.get(field)
        if source not in ALLOWED_SOURCES:
            errors.append(f"{field} 必须是 unknown、user_fact 或 system_rule_new_contact")

    identity = metadata.get("身份标识")
    identity_source = metadata.get("身份标识来源")
    if identity == "待确认" and identity_source != "unknown":
        errors.append("身份标识为待确认时，身份标识来源必须是 unknown")
    if identity not in (None, "", "待确认") and identity_source != "user_fact":
        errors.append("已填写身份标识必须来自 user_fact")

    circle = metadata.get("圈层")
    circle_source = metadata.get("圈层来源")
    if circle == "待确认" and circle_source != "unknown":
        errors.append("圈层为待确认时，圈层来源必须是 unknown")
    if circle not in (None, "", "待确认") and circle_source != "user_fact":
        errors.append("已填写圈层必须来自 user_fact")

    closeness = parse_closeness(metadata.get("亲密度"))
    closeness_source = metadata.get("亲密度来源")
    if closeness == "invalid" or (isinstance(closeness, int) and not 1 <= closeness <= 5):
        errors.append("亲密度必须是 null 或 1—5 的整数")
    elif closeness is None and closeness_source != "unknown":
        errors.append("亲密度未知时，亲密度来源必须是 unknown")
    elif isinstance(closeness, int) and closeness_source != "user_fact":
        errors.append("已填写亲密度必须来自 user_fact")

    comm_status = metadata.get("商业跟进状态")
    comm_source = metadata.get("商业跟进状态来源")
    if comm_status not in ALLOWED_COMMERCIAL_STATUS:
        errors.append(
            "商业跟进状态必须是 待确认、无商业需求、在谈商机A、在谈商机B、在谈商机C 或 已成交老客"
        )
    elif comm_status == "待确认" and comm_source != "unknown":
        errors.append("商业跟进状态为待确认时，商业跟进状态来源必须是 unknown")
    elif comm_status != "待确认" and comm_source != "user_fact":
        errors.append("已确认的商业跟进状态必须来自 user_fact，禁止系统自行猜测")

    stage = metadata.get("关系阶段")
    stage_source = metadata.get("关系阶段来源")
    if stage not in ALLOWED_STAGES:
        errors.append("关系阶段值无效")
    elif stage == "待确认" and stage_source != "unknown":
        errors.append("关系阶段待确认时，来源必须是 unknown")
    elif stage == "认识" and stage_source not in {"user_fact", "system_rule_new_contact"}:
        errors.append("认识阶段只能来自 user_fact 或 system_rule_new_contact")
    elif stage not in {"待确认", "认识"} and stage_source != "user_fact":
        errors.append("熟悉及以上阶段必须来自 user_fact")

    next_followup = metadata.get("下次跟进日")
    if next_followup not in (None, "", "null") and not valid_iso_date(next_followup):
        errors.append("下次跟进日必须是 null 或有效 YYYY-MM-DD 日期")

    if not valid_iso_date(metadata.get("最近更新")):
        errors.append("最近更新必须是有效 YYYY-MM-DD 日期")

    headings, section_map = extract_h2_sections(body)
    for heading, count in Counter(headings).items():
        if count > 1:
            errors.append(f"重复正文章节：{heading}")
    if headings != GOLDEN6_ORDER:
        missing_sections = [s for s in GOLDEN6_ORDER if s not in headings]
        extra_sections = [s for s in headings if s not in GOLDEN6_ORDER]
        if missing_sections:
            errors.append(f"缺少黄金6栏章节：{', '.join(missing_sections)}")
        if extra_sections:
            errors.append(f"存在非黄金6栏二级章节：{', '.join(extra_sections)}")
        if not missing_sections and not extra_sections:
            errors.append("黄金6栏章节顺序不正确")

    rel_section = section_map.get("关系与商业现状", "")
    if "AI猜的" not in rel_section:
        warnings.append("建议在“关系与商业现状”保留“AI猜的”候选提示槽位，防止推测混入人物事实")

    errors.extend(validate_quote_verification(section_map.get("关键原话库", "")))
    errors.extend(validate_followup_semantics(section_map.get("善意人情与待办承诺", "")))

    return Result(path, person_id, sorted(set(errors)), sorted(set(warnings)))


def collect_paths(target: Path) -> list[Path]:
    if target.is_file():
        return [target]
    if target.is_dir():
        return sorted(path for path in target.rglob("*.md") if path.is_file())
    raise FileNotFoundError(target)


def validate_target(target: Path) -> list[Result]:
    paths = collect_paths(target)
    results = [validate_file(path) for path in paths]
    by_id: dict[str, list[Result]] = {}
    for result in results:
        if result.person_id:
            by_id.setdefault(result.person_id, []).append(result)
    for person_id, matches in by_id.items():
        if len(matches) > 1:
            locations = ", ".join(str(item.path) for item in matches)
            for item in matches:
                item.errors.append(f"person_id 重复：{person_id} 出现在 {locations}")
                item.errors.sort()
    return results


def render_text(results: list[Result]) -> None:
    if not results:
        print("WARNING: 没有找到 Markdown 档案")
        return
    for result in results:
        print(f"{'PASS' if result.valid else 'FAIL'} {result.path}")
        for warning in result.warnings:
            print(f"  WARNING: {warning}")
        for error in result.errors:
            print(f"  ERROR: {error}")
    passed = sum(result.valid for result in results)
    print(f"RESULT {passed} passed, {len(results) - passed} failed")


def profile_text(
    *,
    person_id: str,
    closeness: str = "null",
    commercial_status: str = "待确认",
    commercial_source: str | None = None,
    next_followup: str = "null",
    numbered_headings: bool = False,
) -> str:
    closeness_source = "user_fact" if closeness != "null" else "unknown"
    if commercial_source is None:
        commercial_source = "unknown" if commercial_status == "待确认" else "user_fact"
    titles = (
        [f"{idx}. {name}" for idx, name in enumerate(GOLDEN6_ORDER, 1)]
        if numbered_headings
        else GOLDEN6_ORDER
    )
    return f"""---
schema_version: {SCHEMA}
person_id: {person_id}
姓名: 测试人物
身份标识: 测试身份
身份标识来源: user_fact
圈层: 待确认
圈层来源: unknown
亲密度: {closeness}
亲密度来源: {closeness_source}
商业跟进状态: {commercial_status}
商业跟进状态来源: {commercial_source}
关系阶段: 认识
关系阶段来源: system_rule_new_contact
下次跟进日: {next_followup}
语音识别变体: ["测试别名"]
最近更新: 2026-12-17
---

# 测试人物 · 测试身份

## {titles[0]}

- 常用称呼／别名：测试别名
- 机构／角色与背景：测试身份

## {titles[1]}

- 当前关系概括：刚认识
- 历史成交与合作事实：暂无
- 当前商机或合作推进：暂无
- 关系意向：暂无
- 我的感受观察：暂无
- AI猜的（候选提示，绝不写成确定事实）：无

## {titles[2]}

### TA 在乎的事与相处边界

- TA 真正在乎的人或事：待确认
- 相处偏好与边界：待确认

### 当前需求记录

- 状态：unknown
- 需求原文或转述：待确认
- 内容归属：客观发生的事

## {titles[3]}

- 暂无已核验原话。

## {titles[4]}

### 2026-12-17 · 初次线下交流

- 发生了什么（客观发生的事）：线下交流 30 分钟
- 内容归属：客观发生的事
- 说话人核验：user_direct
- 日期原文：今天
- 日期换算：2026-12-17
- 日期来源：system_computed
- 来源记录：对话直接输入
- 幂等键：{person_id[-8:]}_20261217_初次线下交流

## {titles[5]}

### 善意人情记录

- 暂无记录

### 待办承诺与下次跟进

- 状态：unknown
- 承诺原文：暂无明确行动承诺
- 到期日：null
"""


def self_test() -> int:
    checks: list[tuple[str, bool, str]] = []

    def check(name: str, condition: bool, detail: str = "") -> None:
        checks.append((name, condition, detail))

    with tempfile.TemporaryDirectory() as directory:
        root = Path(directory)

        valid_id = "person_20261217_ab12cd34"
        valid = root / "测试人物--测试身份--ab12cd34.md"
        valid.write_text(profile_text(person_id=valid_id), encoding="utf-8")
        result = validate_file(valid)
        check("valid default golden6 profile (商业跟进状态=待确认)", result.valid, str(result.errors))

        numbered_id = "person_20261217_ef56gh78"
        numbered = root / "测试人物--测试身份--ef56gh78.md"
        numbered.write_text(
            profile_text(
                person_id=numbered_id,
                closeness="4",
                commercial_status="在谈商机A",
                next_followup="2026-12-24",
                numbered_headings=True,
            ),
            encoding="utf-8",
        )
        result = validate_file(numbered)
        check("valid numbered golden6 profile with confirmed deal A", result.valid, str(result.errors))

        bad_comm_id = "person_20261217_cm11cm22"
        bad_comm = root / "测试人物--测试身份--cm11cm22.md"
        bad_comm.write_text(
            profile_text(
                person_id=bad_comm_id,
                commercial_status="无商业需求",
                commercial_source="unknown",
            ),
            encoding="utf-8",
        )
        result = validate_file(bad_comm)
        check(
            "reject unconfirmed commercial status guess",
            any("商业跟进状态" in item and "user_fact" in item for item in result.errors),
            str(result.errors),
        )

        bad_comm_val_id = "person_20261217_cm33cm44"
        bad_comm_val = root / "测试人物--测试身份--cm33cm44.md"
        bad_comm_val.write_text(
            profile_text(
                person_id=bad_comm_val_id,
                commercial_status="已成交老客+在谈商机A",
                commercial_source="user_fact",
            ),
            encoding="utf-8",
        )
        result = validate_file(bad_comm_val)
        check(
            "enforce single-tag 5+1 commercial status enum",
            any("商业跟进状态必须是" in item for item in result.errors),
            str(result.errors),
        )

        bad_source_id = "person_20261217_ij90kl12"
        bad_source = root / "测试人物--测试身份--ij90kl12.md"
        bad_source.write_text(
            profile_text(person_id=bad_source_id).replace("圈层: 待确认", "圈层: 外圈"),
            encoding="utf-8",
        )
        result = validate_file(bad_source)
        check(
            "reject inferred circle",
            any("圈层" in item and "user_fact" in item for item in result.errors),
            str(result.errors),
        )

        bad_stage_id = "person_20261217_mn34op56"
        bad_stage = root / "测试人物--测试身份--mn34op56.md"
        bad_stage.write_text(
            profile_text(person_id=bad_stage_id).replace("关系阶段: 认识", "关系阶段: 熟悉"),
            encoding="utf-8",
        )
        result = validate_file(bad_stage)
        check(
            "reject automatic stage upgrade",
            any("熟悉及以上" in item for item in result.errors),
            str(result.errors),
        )

        desire_id = "person_20261217_qr78st90"
        desire = root / "测试人物--测试身份--qr78st90.md"
        desire.write_text(
            profile_text(person_id=desire_id).replace(
                "- 状态：unknown\n- 承诺原文：暂无明确行动承诺\n",
                "- 状态：open\n- 承诺原文：我希望以后每月和她交流一次。\n",
            ),
            encoding="utf-8",
        )
        result = validate_file(desire)
        check(
            "reject desire as open follow-up",
            any("关系意向" in item for item in result.errors),
            str(result.errors),
        )

        unverified_quote_id = "person_20261217_uv12wx34"
        unverified_quote = root / "测试人物--测试身份--uv12wx34.md"
        unverified_quote.write_text(
            profile_text(person_id=unverified_quote_id).replace(
                "- 暂无已核验原话。",
                '- 2026-12-17：“这句多人录音没核实是谁说的”（speaker_unverified）',
            ),
            encoding="utf-8",
        )
        result = validate_file(unverified_quote)
        check(
            "reject speaker_unverified quote in 关键原话库",
            any("speaker_unverified" in item for item in result.errors),
            str(result.errors),
        )

        bad_followup_date_id = "person_20261217_yz56ab78"
        bad_followup_date = root / "测试人物--测试身份--yz56ab78.md"
        bad_followup_date.write_text(
            profile_text(person_id=bad_followup_date_id, next_followup="下周三"),
            encoding="utf-8",
        )
        result = validate_file(bad_followup_date)
        check(
            "reject non-ISO 下次跟进日",
            any("下次跟进日" in item for item in result.errors),
            str(result.errors),
        )

        duplicate = root / "另一个人--测试身份--ab12cd34.md"
        duplicate.write_text(profile_text(person_id=valid_id), encoding="utf-8")
        results = validate_target(root)
        check(
            "detect duplicate person id",
            sum(any("person_id 重复" in error for error in item.errors) for item in results) == 2,
            str([item.errors for item in results]),
        )

    for name, passed, detail in checks:
        print(f"{'PASS' if passed else 'FAIL'} {name}{'' if passed else f': {detail}'}")
    failures = sum(not passed for _, passed, _ in checks)
    print(f"RESULT {len(checks) - failures} passed, {failures} failed")
    return 1 if failures else 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("target", nargs="?", type=Path)
    parser.add_argument("--json", action="store_true")
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    if args.self_test:
        return self_test()
    if args.target is None:
        parser.error("target is required unless --self-test is used")
    try:
        results = validate_target(args.target)
    except (OSError, FileNotFoundError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2
    if args.json:
        print(json.dumps([result.as_dict() for result in results], ensure_ascii=False, indent=2))
    else:
        render_text(results)
    return 0 if results and all(result.valid for result in results) else 1


if __name__ == "__main__":
    raise SystemExit(main())
