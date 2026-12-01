#!/usr/bin/env python3
"""Regression tests for render_author_layout.py allowlist security and Markdown checks."""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


SCRIPT_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPT_DIR))

import render_author_layout as renderer  # noqa: E402


MINIMAL_TEMPLATE = """<!DOCTYPE html>
<html lang="zh-CN">
<head><meta charset="UTF-8"><title>{{TITLE}}</title></head>
<body>
  <header><h1>{{TITLE}}</h1><p>{{PREVIEW_HINT}}</p></header>
  <main>{{BODY_HTML}}</main>
</body>
</html>
"""

SAFE_PROFILE = {
    "template": "template.html",
    "paragraph_style": "margin:0 0 18px;font-size:16px;line-height:1.8;color:#333;",
    "strong_style": "font-weight:700;color:#111;",
    "divider_html": '<hr style="border:none;border-top:1px solid #ddd;margin:24px 0;">',
}


class RenderAuthorLayoutTests(unittest.TestCase):
    def test_clean_markdown_renders(self) -> None:
        title, body = renderer.render_markdown("# 测试标题\n\n第一段包含**重点词**。\n\n***\n\n第二段。", SAFE_PROFILE)
        self.assertEqual(title, "测试标题")
        self.assertIn("<strong style=", body)
        self.assertIn("<hr style=", body)

    def test_divider_only_body_rejected(self) -> None:
        with self.assertRaises(ValueError):
            renderer.render_markdown("# 只有分隔线\n\n***\n\n***", SAFE_PROFILE)

    def test_unsafe_divider_html_rejected(self) -> None:
        bad_profile = dict(SAFE_PROFILE, divider_html='<img src="x" onerror="alert(1)">')
        with self.assertRaises(ValueError):
            renderer.render_markdown("# 标题\n\n正文。", bad_profile)

    def test_fragment_allowlist_blocks_xss(self) -> None:
        for payload in (
            '<p onclick="alert(1)">hi</p>',
            '<script>alert(1)</script><p>hi</p>',
            '<a href="javascript:alert(1)">link</a>',
            '<iframe src="https://example.com"></iframe>',
            '<p style="background:expression(alert(1))">hi</p>',
        ):
            with self.assertRaises(ValueError):
                renderer.validate_safe_fragment(payload)

    def test_template_path_traversal_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            profile_path = Path(tmp) / "sub" / "layout.json"
            profile_path.parent.mkdir()
            with self.assertRaises(ValueError):
                renderer.resolve_template_path(profile_path, "../outside.html")

    def test_cli_end_to_end(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "template.html").write_text(MINIMAL_TEMPLATE, encoding="utf-8")
            profile = root / "layout.json"
            profile.write_text(json.dumps(SAFE_PROFILE), encoding="utf-8")
            md = root / "article.md"
            md.write_text("# 标题\n\n一段真实内容。\n", encoding="utf-8")
            out = root / "preview.html"
            proc = subprocess.run(
                [sys.executable, str(SCRIPT_DIR / "render_author_layout.py"), "--profile", str(profile), "--input", str(md), "--output", str(out)],
                capture_output=True,
                text=True,
                check=True,
            )
            data = json.loads(proc.stdout)
            self.assertEqual(data["publication_status"], "local-preview-only")
            self.assertIn("一段真实内容。", out.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
