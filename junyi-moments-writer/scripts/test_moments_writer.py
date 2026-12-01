#!/usr/bin/env python3
"""Regression tests for junyi-moments-writer deterministic checker."""

from __future__ import annotations

import sys
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPT_DIR))

import check_moments_draft as checker  # noqa: E402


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


def main() -> int:
    clean_post = """今天陪一位做制造的老板复盘团队用 AI 的卡点。

聊到一半突然发现，大家其实卡在同一件事上：每个人都把经验留在自己脑子里，AI 根本无从下手。

后来我们现场用半小时把老员工最常做的三步写成清单，新人照着跑了一遍，马上就顺了。

工具迭代很快，真正值钱的还是你把做事的判断沉淀下来。
"""
    check("clean post passes", not checker.check_draft(clean_post), str(checker.check_draft(clean_post)))

    bad_contrast = "做好这件事不是靠工具，而是靠你的底层思考。"
    issues = checker.check_draft(bad_contrast)
    check("detects contrastive cliché", any("不是…而是" in item for item in issues), str(issues))

    bad_contrast_space = "这件事不是运气， 是长期积累。另外它并非偶然, 是必然。"
    issues_sp = checker.check_draft(bad_contrast_space)
    check("detects spaced comma contrastive clichés", len(issues_sp) == 2, str(issues_sp))

    bad_contrast2 = "这并非技巧问题，而是认知问题。而且它不只是提效，更是重构。"
    issues2 = checker.check_draft(bad_contrast2)
    check("detects 并非 and 不只是 clichés", len(issues2) == 2, str(issues2))

    bad_jargon = "今天把 README 落盘到 Markdown，还省了不少 Token 和语料。"
    issues3 = checker.check_draft(bad_jargon)
    check("detects internal tech jargon", len(issues3) >= 4, str(issues3))
    check("allow_tech_jargon skips jargon checks", not checker.check_draft(bad_jargon, allow_tech_jargon=True))

    cjk_adjacent = "今天教大家用Markdown写文档，再看README里的Token消耗。"
    issues_cjk = checker.check_draft(cjk_adjacent)
    check("detects CJK-adjacent English tech jargon", len(issues_cjk) == 3, str(issues_cjk))

    github_ok = "开源地址放 GitHub 了，欢迎大家试用。"
    check("does not false-positive GitHub as Git", not checker.check_draft(github_ok), str(checker.check_draft(github_ok)))

    bad_dash = "今天聊完突然明白了——原来问题出在第一步。"
    issues_dash = checker.check_draft(bad_dash)
    check("detects em-dash by default", any("em-dash" in item for item in issues_dash), str(issues_dash))
    check("allow_em_dash skips em-dash", not checker.check_draft(bad_dash, allow_em_dash=True))

    attributed_quote = '> 嘉宾原话：「这件事不是工具问题，而是流程问题——先理顺再上工具。」'
    check(
        "skips attributed third-party verbatim blockquote",
        not checker.check_draft(attributed_quote),
        str(checker.check_draft(attributed_quote)),
    )

    bad_lecture = "很多人不懂一个底层逻辑，今天送给创业者三句话。"
    issues4 = checker.check_draft(bad_lecture)
    check("detects lecturing cliché", any("lecturing" in item for item in issues4), str(issues4))

    bad_encoding = "这里有乱码 \ufffd 需要修复。"
    issues5 = checker.check_draft(bad_encoding)
    check("detects U+FFFD", any("U+FFFD" in item for item in issues5), str(issues5))

    print(f"RESULT {PASS} passed, {FAIL} failed")
    return 1 if FAIL else 0


if __name__ == "__main__":
    raise SystemExit(main())
