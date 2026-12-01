#!/usr/bin/env python3
"""Deterministic pre-delivery quality checker for WeChat Moments drafts (stdlib only)."""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path


CONTRASTIVE_PATTERNS = [
    ("banned contrastive cliché (不是…而是/是)", re.compile(r"不是[^。\n！？?!]{0,40}(?:而是|[，,]\s*是)")),
    ("banned contrastive cliché (并非…而是/是)", re.compile(r"并非[^。\n！？?!]{0,40}(?:而是|[，,]\s*是)")),
    ("banned contrastive cliché (不只是…更是/也是)", re.compile(r"不只是[^。\n！？?!]{0,40}(?:更是|也是)")),
]

# Use ASCII identifier boundaries so Chinese characters adjacent to English words
# (e.g. "用Markdown写") are still caught, while compound words like "GitHub" are not.
TECH_JARGON_PATTERNS = [
    ("internal tech jargon: README", re.compile(r"(?<![A-Za-z0-9_])README(?![A-Za-z0-9_])", re.IGNORECASE)),
    ("internal tech jargon: Markdown", re.compile(r"(?<![A-Za-z0-9_])Markdown(?![A-Za-z0-9_])", re.IGNORECASE)),
    ("internal tech jargon: Token", re.compile(r"(?<![A-Za-z0-9_])Tokens?(?![A-Za-z0-9_])", re.IGNORECASE)),
    ("internal tech jargon: Harness", re.compile(r"(?<![A-Za-z0-9_])Harness(?![A-Za-z0-9_])", re.IGNORECASE)),
    ("internal tech jargon: Git", re.compile(r"(?<![A-Za-z0-9_])Git(?![A-Za-z0-9_])")),
    ("internal tech jargon: 落盘", re.compile(r"落盘")),
    ("internal tech jargon: 上下文压缩", re.compile(r"上下文压缩")),
    ("internal tech jargon: 语料", re.compile(r"语料")),
]

LECTURE_PATTERNS = [
    ("lecturing cliché", re.compile(r"(?:很多人不懂一个底层逻辑|送给.{0,8}三句话|记住这(?:三|几)条法则)")),
]

EM_DASH_PATTERN = re.compile(r"——|—")

# Attributed third-party verbatim blockquote, e.g.: > 张三：「不是……而是……」
ATTRIBUTED_QUOTE_LINE = re.compile(r"^>\s*[^：:\s]{1,20}[:：]\s*[「“\"].+[」”\"]\s*$")


def check_draft(
    text: str,
    *,
    allow_tech_jargon: bool = False,
    allow_em_dash: bool = False,
) -> list[str]:
    issues: list[str] = []
    if "\ufffd" in text:
        issues.append("encoding: contains U+FFFD replacement character")

    for line_no, raw_line in enumerate(text.splitlines(), start=1):
        line = raw_line.strip()
        if not line:
            continue
        if ATTRIBUTED_QUOTE_LINE.match(line):
            continue
        if not allow_em_dash and EM_DASH_PATTERN.search(line):
            issues.append(f"L{line_no} em-dash found (prefer comma, colon, or newline): {line[:40]}")
        for label, pattern in CONTRASTIVE_PATTERNS:
            match = pattern.search(line)
            if match:
                issues.append(f"L{line_no} {label}: {match.group(0)}")
        if not allow_tech_jargon:
            for label, pattern in TECH_JARGON_PATTERNS:
                match = pattern.search(line)
                if match:
                    issues.append(f"L{line_no} {label}: {match.group(0)}")
        for label, pattern in LECTURE_PATTERNS:
            match = pattern.search(line)
            if match:
                issues.append(f"L{line_no} {label}: {match.group(0)}")
    return issues


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("draft", type=Path, help="Path to a UTF-8 Markdown or text draft")
    parser.add_argument(
        "--allow-tech-jargon",
        action="store_true",
        help="Skip internal tech jargon checks (for developer-audience posts)",
    )
    parser.add_argument(
        "--allow-em-dash",
        action="store_true",
        help="Skip em-dash checks",
    )
    args = parser.parse_args()

    try:
        text = args.draft.read_text(encoding="utf-8")
    except (OSError, UnicodeError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1

    issues = check_draft(
        text,
        allow_tech_jargon=args.allow_tech_jargon,
        allow_em_dash=args.allow_em_dash,
    )
    if issues:
        print("Moments draft check failed:")
        for issue in issues:
            print(f"- {issue}")
        return 1

    print("Moments draft check passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
