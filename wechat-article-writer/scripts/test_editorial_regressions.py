#!/usr/bin/env python3
"""Static contract tests for the two blind-review regressions."""
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]


class EditorialRegressionTests(unittest.TestCase):
    def test_image_post_preserves_functional_specificity(self):
        text = (ROOT / "references/format-image-post.md").read_text(encoding="utf-8")
        for phrase in ("可信度", "因果", "关系距离", "关键变量", "删除测试", "隐私脱敏不等于抽象化"):
            self.assertIn(phrase, text)

    def test_conversion_allows_but_does_not_quota_numbering(self):
        text = (ROOT / "references/conversion-structure.md").read_text(encoding="utf-8")
        for phrase in ("什么时候使用编号", "不预设三点", "不同的决策功能", "唯一下一步", "不是固定四节"):
            self.assertIn(phrase, text)

    def test_skill_routes_conversion_conditionally(self):
        text = (ROOT / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn("content_job=conversion", text)
        self.assertIn("references/conversion-structure.md", text)
        self.assertIn("不等于禁止有决策价值的结构", text)


if __name__ == "__main__":
    unittest.main()
