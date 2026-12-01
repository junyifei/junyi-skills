#!/usr/bin/env python3
"""Regression tests for junyi-workbench-starter safe create-only initializer."""

from __future__ import annotations

import json
import sys
import tempfile
from pathlib import Path


SCRIPT_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPT_DIR))

import init_workbench as tool  # noqa: E402


PASS = 0
FAIL = 0


def check(name: str, condition: bool, detail: str = "") -> None:
    global PASS, FAIL
    if condition:
        PASS += 1
        print(f"PASS {name}")
    else:
        FAIL += 1
        print(f"FAIL {name}: {detail}")


def sample_plan() -> dict:
    return {
        "top_folders": [
            "01｜推进中的事",
            "02｜日常与记录",
            "03｜内容与知识资产",
            "99｜收件箱",
        ],
        "project": {
            "top_folder": "01｜推进中的事",
            "slug": "新品内测筹备",
            "readme_content": "# 新品内测筹备\n\n## 1. 目标\n- 本周五前跑通首批 5 位种子用户体验。\n\n## 2. 现状\n- 待补充（未提供）\n",
        },
        "files": {
            "USER.md": "# 阿明｜个人与业务母版\n\n- 日常称呼：阿明\n- 隐私边界：待补充（未提供）\n",
            "CLAUDE.md": "# 本地工作台 AI 协作总则\n\n先读 USER.md 与 00｜工作台入口.md。\n",
            "AGENTS.md": "# 本地工作台 AI 协作总则\n\n先读 USER.md 与 00｜工作台入口.md。\n",
            "00｜工作台入口.md": "# 工作台总入口\n\n- [新品内测筹备](01｜推进中的事/新品内测筹备/README.md)\n",
        },
    }


def main() -> int:
    with tempfile.TemporaryDirectory() as tmp:
        base = Path(tmp)
        plan_path = base / "plan.json"
        plan_path.write_text(json.dumps(sample_plan(), ensure_ascii=False), encoding="utf-8")

        # 1. Preview does not mutate target root
        target = base / "new_workbench"
        _, resolved, digest = tool.preview_plan(plan_path, target)
        check("preview does not create root", not target.exists())

        # 2. Tampered hash rejected
        tampered = False
        try:
            tool.apply_plan(plan_path, target, "0" * 64)
        except ValueError:
            tampered = True
        check("mismatched confirmation hash rejected", tampered and not target.exists())

        # 3. Clean apply creates exact golden 4-piece set & zero empty-shell READMEs
        result = tool.apply_plan(plan_path, target, digest)
        check("apply creates expected 5 files", len(result["created_files"]) == 5, str(result))
        readme_files = list(resolved.rglob("README.md"))
        check(
            "only 1 project README created (no empty-shell README spam)",
            len(readme_files) == 1 and readme_files[0].parent.name == "新品内测筹备",
            str(readme_files),
        )

        # 4. Non-empty root strictly rejected (protects existing USER.md / vault)
        non_empty_rejected = False
        try:
            tool.preview_plan(plan_path, target)
        except ValueError as exc:
            non_empty_rejected = "not empty" in str(exc)
        check("non-empty directory rejected without mutation", non_empty_rejected)

        # 5. Plan change after preview invalidates confirmation hash
        target2 = base / "wb2"
        _, _, digest2 = tool.preview_plan(plan_path, target2)
        modified = sample_plan()
        modified["files"]["USER.md"] += "\n额外改动\n"
        plan_path.write_text(json.dumps(modified, ensure_ascii=False), encoding="utf-8")
        stale_rejected = False
        try:
            tool.apply_plan(plan_path, target2, digest2)
        except ValueError:
            stale_rejected = True
        check("plan modified after preview rejected", stale_rejected and not target2.exists())

        # 6. Path traversal & disallowed file keys rejected
        bad_plan = sample_plan()
        bad_plan["project"]["slug"] = "../escape"
        traversal_rejected = False
        try:
            tool.normalize_and_validate_plan(bad_plan)
        except ValueError:
            traversal_rejected = True
        check("path traversal slug rejected", traversal_rejected)

        bad_files = sample_plan()
        bad_files["files"]["EXTRA.sh"] = "echo hi"
        extra_rejected = False
        try:
            tool.normalize_and_validate_plan(bad_files)
        except ValueError:
            extra_rejected = True
        check("disallowed root file key rejected", extra_rejected)

        # 7. Symlink target rejected
        real_dir = base / "real_empty"
        real_dir.mkdir()
        sym_dir = base / "symlink_root"
        sym_dir.symlink_to(real_dir)
        plan_path.write_text(json.dumps(sample_plan(), ensure_ascii=False), encoding="utf-8")
        sym_rejected = False
        try:
            tool.preview_plan(plan_path, sym_dir)
        except ValueError:
            sym_rejected = True
        check("symlink target root rejected", sym_rejected)

    print(f"RESULT {PASS} passed, {FAIL} failed")
    return 1 if FAIL else 0


if __name__ == "__main__":
    raise SystemExit(main())
