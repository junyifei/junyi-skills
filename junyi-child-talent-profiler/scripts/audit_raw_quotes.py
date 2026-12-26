#!/usr/bin/env python3
"""
child-talent-profiler 确定性防伪核查与成稿门禁工具

子命令：
1. verify-quotes  在原始逐字稿目录中检索候选引文/关键词，输出前后 N 行原始对话，
                  并自动标记疑似「短视频/媒体外放串音」与「成人引导/采访话术」风险。
2. lint-report    对产出的 Markdown 或 HTML 报告执行禁用句式、黑话、HTML 标签平衡与公开脱敏检查。
"""

import argparse
import os
import re
import sys
from html.parser import HTMLParser


MEDIA_BLEED_PATTERNS = [
    r"观众朋友",
    r"这期视频",
    r"下期视频",
    r"点赞",
    r"关注我",
    r"直播间",
    r"评论区",
    r"老铁们",
    r"大家好，今天我来给你们",
    r"欢迎收听",
    r"凯叔",
]

ADULT_SCAFFOLD_PATTERNS = [
    r"采访一下",
    r"跟妈妈说",
    r"跟爸爸说",
    r"眼睛看这",
    r"你可以先做一个",
    r"我先念完再决定",
    r"拍一下",
    r"录一下",
    r"发视频号",
]

FORBIDDEN_PROSE_PATTERNS = [
    (r"不是[^，。！？\n“”「」]{1,30}而是", "禁用对举句式：不是…而是"),
    (r"不是[^，。！？\n“”「」]{1,20}，是", "禁用对举句式：不是…，是"),
    (r"并非[^，。！？\n“”「」]{1,30}而是", "禁用对举句式：并非…而是"),
    (r"不只是[^，。！？\n“”「」]{1,30}更是", "禁用对举句式：不只是…更是"),
    (r"不仅[^，。！？\n“”「」]{1,35}更", "禁用递进包装句式：不仅…更"),
    (r"关键链路与变量|核心硬约束|一刀验证|直接破局|底层抓手|认知闭环", "禁用生造方法论黑话"),
    (r"AI\s*只是工具|AI\s*本质上是提效工具|只是个提效工具", "触碰人机关系硬红线表述"),
]

PUBLIC_SENSITIVE_PATTERNS = [
    (r"\b\d{7,10}\b", "疑似学号或证件数字串（公开模式需人工核查或隐去）"),
    (r"现金流|月收入|净利\s*\d+|房租和学费", "疑似家庭财务私密信息"),
]


class HTMLBalanceChecker(HTMLParser):
    VOID_TAGS = {
        "area", "base", "br", "col", "embed", "hr", "img",
        "input", "link", "meta", "param", "source", "track", "wbr",
    }

    def __init__(self):
        super().__init__()
        self.stack = []

    def handle_starttag(self, tag, attrs):
        if tag.lower() not in self.VOID_TAGS:
            self.stack.append(tag.lower())

    def handle_endtag(self, tag):
        t = tag.lower()
        if t in self.VOID_TAGS:
            return
        if self.stack and self.stack[-1] == t:
            self.stack.pop()
        else:
            raise ValueError(f"HTML 标签不匹配: 遇到 </{t}>，当前栈尾为 {self.stack[-5:]}")


def cmd_verify_quotes(args: argparse.Namespace) -> int:
    root = args.transcripts_dir
    if not os.path.isdir(root):
        print(f"[ERROR] 原始逐字稿目录不存在: {root}", file=sys.stderr)
        return 2

    query = args.query
    ctx = args.context
    matches_found = 0

    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = sorted(d for d in dirnames if not d.startswith("."))
        for fn in sorted(filenames):
            if not fn.endswith(".md") and not fn.endswith(".txt"):
                continue
            fp = os.path.join(dirpath, fn)
            try:
                lines = open(fp, encoding="utf-8", errors="ignore").readlines()
            except OSError:
                continue

            for idx, line in enumerate(lines):
                if query in line:
                    matches_found += 1
                    start = max(0, idx - ctx)
                    end = min(len(lines), idx + ctx + 1)
                    window_text = "".join(lines[start:end])

                    media_flags = [p for p in MEDIA_BLEED_PATTERNS if re.search(p, window_text)]
                    scaffold_flags = [p for p in ADULT_SCAFFOLD_PATTERNS if re.search(p, window_text)]

                    rel = os.path.relpath(fp, root)
                    print("=" * 76)
                    print(f"[MATCH #{matches_found}] {rel}:L{idx + 1}")
                    if media_flags:
                        print(f"  ⚠️ 高度疑似【外放视频/有声书串音】特征词命中: {', '.join(media_flags)}")
                    if scaffold_flags:
                        print(f"  ⚠️ 检测到【成人现场引导/镜头采访脚手架】特征词: {', '.join(scaffold_flags)}")
                    print("-" * 76)
                    for j in range(start, end):
                        marker = ">>" if j == idx else "  "
                        print(f"{marker} L{j + 1:4d}: {lines[j].rstrip()}")
                    print()

                    if matches_found >= args.max_hits:
                        print(f"[INFO] 已达最大显示条数 {args.max_hits}，停止继续输出。")
                        return 0

    if matches_found == 0:
        print(f"[WARN] 在 {root} 中未检索到原话片段: {query!r}（请警惕二次笔记改写或虚构，尝试缩短关键词重查）")
        return 1
    return 0


def strip_base64_and_scripts(text: str, is_html: bool) -> str:
    if not is_html:
        return text
    cleaned = re.sub(r"data:image/[a-zA-Z0-9.+-]+;base64,[A-Za-z0-9+/=]+", "__BASE64_IMAGE__", text)
    cleaned = re.sub(r"<script\b[^>]*>.*?</script>", "", cleaned, flags=re.DOTALL | re.IGNORECASE)
    cleaned = re.sub(r"<style\b[^>]*>.*?</style>", "", cleaned, flags=re.DOTALL | re.IGNORECASE)
    return cleaned


def cmd_lint_report(args: argparse.Namespace) -> int:
    fp = args.file
    if not os.path.isfile(fp):
        print(f"[ERROR] 待检文件不存在: {fp}", file=sys.stderr)
        return 2

    raw = open(fp, encoding="utf-8").read()
    is_html = fp.lower().endswith(".html")
    issues = []

    if is_html:
        checker = HTMLBalanceChecker()
        try:
            checker.feed(raw)
            if checker.stack:
                issues.append(f"HTML 存在未闭合标签: {checker.stack[:8]}")
        except ValueError as exc:
            issues.append(str(exc))

    prose = strip_base64_and_scripts(raw, is_html)

    for idx, line in enumerate(prose.splitlines(), 1):
        for pat, label in FORBIDDEN_PROSE_PATTERNS:
            for m in re.finditer(pat, line):
                issues.append(f"L{idx}: {label} -> {m.group(0)!r}")

        if args.public:
            for pat, label in PUBLIC_SENSITIVE_PATTERNS:
                for m in re.finditer(pat, line):
                    issues.append(f"L{idx}: [公开脱敏告警] {label} -> {m.group(0)!r}")

    if issues:
        print(f"[FAIL] 共检出 {len(issues)} 项门禁问题：")
        for item in issues[:40]:
            print(f"  - {item}")
        return 1

    mode_str = "公开脱敏模式" if args.public else "内部报告模式"
    print(f"[PASS] {os.path.basename(fp)} 门禁检查全部通过（{mode_str}，HTML闭合与禁用句式 0 违规）。")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="child-talent-profiler 原话核验与报告门禁工具")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_ver = sub.add_parser("verify-quotes", help="回查原始逐字稿并标记串音/成人脚手架风险")
    p_ver.add_argument("--transcripts-dir", required=True, help="原始逐字稿目录绝对路径")
    p_ver.add_argument("--query", required=True, help="待核实的原话片段或关键词")
    p_ver.add_argument("--context", type=int, default=25, help="展示前后上下文行数（默认 25）")
    p_ver.add_argument("--max-hits", type=int, default=10, help="最多输出命中处数（默认 10）")
    p_ver.set_defaults(func=cmd_verify_quotes)

    p_lint = sub.add_parser("lint-report", help="检查产出报告的句式禁令、HTML闭合与公开脱敏")
    p_lint.add_argument("--file", required=True, help="待检 Markdown 或 HTML 报告路径")
    p_lint.add_argument("--public", action="store_true", help="启用公开发布脱敏检查")
    p_lint.set_defaults(func=cmd_lint_report)

    args = parser.parse_args()
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
