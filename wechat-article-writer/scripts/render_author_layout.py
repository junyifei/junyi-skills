#!/usr/bin/env python3
"""Render clean article Markdown or reviewed HTML using a trusted local author profile."""

from __future__ import annotations

import argparse
import html
import json
import re
from html.parser import HTMLParser
from pathlib import Path


ALLOWED_TAGS = {
    "p", "strong", "em", "b", "i", "u", "span", "br", "hr",
    "section", "div", "blockquote", "h1", "h2", "h3", "h4",
    "ul", "ol", "li", "img", "figure", "figcaption", "a",
    "table", "thead", "tbody", "tr", "th", "td", "code", "pre",
}

ALLOWED_ATTRS = {
    "style", "class", "src", "alt", "href", "title",
    "width", "height", "colspan", "rowspan",
}

UNSAFE_URI = re.compile(r"^\s*(?:javascript|vbscript|data\s*:\s*text/html)\s*:", re.I)
UNSAFE_STYLE = re.compile(r"(?:expression\s*\(|javascript\s*:|vbscript\s*:|@import|-moz-binding|behavior\s*:)", re.I)


class VisibleText(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.parts: list[str] = []

    def handle_data(self, data: str) -> None:
        self.parts.append(data)


class FragmentAllowlistValidator(HTMLParser):
    """Strict allowlist validator for non-executable HTML fragments."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.errors: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        lower = tag.lower()
        if lower not in ALLOWED_TAGS:
            self.errors.append(f"disallowed HTML tag: <{lower}>")
            return
        for attr_name, attr_val in attrs:
            name = attr_name.lower()
            val = attr_val or ""
            if name.startswith("on") or name not in ALLOWED_ATTRS:
                self.errors.append(f"disallowed attribute on <{lower}>: {name}")
                continue
            if name in {"href", "src"} and UNSAFE_URI.search(val):
                self.errors.append(f"unsafe URI in {name} on <{lower}>")
            if name == "style" and UNSAFE_STYLE.search(val):
                self.errors.append(f"unsafe CSS expression in style on <{lower}>")

    def handle_startendtag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        self.handle_starttag(tag, attrs)


def validate_safe_fragment(fragment: str, label: str = "HTML fragment") -> None:
    validator = FragmentAllowlistValidator()
    validator.feed(fragment)
    validator.close()
    if validator.errors:
        raise ValueError(f"{label} failed allowlist check: " + "; ".join(validator.errors))


def validate_safe_template(template: str) -> None:
    if re.search(r"<(?:script|iframe|object|embed)\b|\son[a-z]+\s*=|javascript\s*:", template, re.I):
        raise ValueError("Template must be a trusted non-executable local HTML file (no scripts or inline handlers).")


def resolve_template_path(profile_path: Path, template_rel: str) -> Path:
    base = profile_path.parent.resolve()
    resolved = (base / template_rel).resolve()
    try:
        resolved.relative_to(base)
    except ValueError as exc:
        raise ValueError("Template path escapes profile directory.") from exc
    return resolved


def render_markdown(source: str, profile: dict[str, str]) -> tuple[str, str]:
    source = source.strip()
    if not source.startswith("# "):
        raise ValueError("Input must start with one article title (# ). Remove frontmatter first.")
    title, _, source = source.partition("\n")
    title = title[2:].strip()
    if not title:
        raise ValueError("Article title is empty.")
    if not source.strip():
        raise ValueError("Article body is empty.")
    if re.search(r"<|编辑记录|历史存档|^#{1,6} |^\s*[-+>] |^\s*\d+[.)] |```|\[|\||^---\s*$", source, re.M):
        raise ValueError("Input contains metadata, archives or unsupported Markdown. Prepare clean paragraphs, or use reviewed --body-html.")

    divider_html = profile.get("divider_html", "")
    if divider_html:
        validate_safe_fragment(divider_html, label="profile.divider_html")
    paragraph_style = profile["paragraph_style"]
    strong_style = profile["strong_style"]
    for style_key, style_val in (("paragraph_style", paragraph_style), ("strong_style", strong_style)):
        if UNSAFE_STYLE.search(style_val):
            raise ValueError(f"Unsafe CSS in profile.{style_key}")

    output: list[str] = []
    expected: list[str] = []
    for block in re.split(r"\n\s*\n", source.strip()):
        if block.strip() == "***":
            output.append(divider_html)
            continue
        plain = block.replace("**", "")
        if "*" in plain or "`" in plain or "_" in plain:
            raise ValueError("Unsupported inline Markdown; preserve it via reviewed --body-html.")
        if block.count("**") % 2:
            raise ValueError("Unbalanced bold markers.")
        rendered = html.escape(block)
        rendered = re.sub(
            r"\*\*(.*?)\*\*",
            lambda m: '<strong style="' + html.escape(strong_style, quote=True) + '">' + m[1] + "</strong>",
            rendered,
            flags=re.S,
        )
        output.append('<p style="' + html.escape(paragraph_style, quote=True) + '">' + rendered + "</p>")
        expected.append(plain)

    if not expected or not "".join(expected).strip():
        raise ValueError("Article body has no visible text content (divider-only input is rejected).")

    body = "".join(output)
    validate_safe_fragment(body, label="rendered body")
    parsed = VisibleText()
    parsed.feed(body)
    normalize = lambda s: re.sub(r"\s+", "", s)
    if normalize("".join(parsed.parts)) != normalize("".join(expected)):
        raise ValueError("Rendered body does not match input.")
    return title, body


def main() -> int:
    parser = argparse.ArgumentParser(
        description=(
            "Render clean article Markdown or a reviewed HTML fragment into a local preview page "
            "using a trusted local author layout_profile JSON + HTML template. "
            "Example: python3 render_author_layout.py --profile layout.json --input article.md --output preview.html"
        )
    )
    parser.add_argument("--profile", type=Path, required=True, help="Trusted local JSON layout profile (see configuration-contract.md)")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--input", type=Path, help="Clean Markdown: # title, paragraphs, **bold**, *** dividers only")
    group.add_argument("--body-html", type=Path, help="Reviewed HTML fragment (allowlist-validated; no scripts or page wrapper)")
    parser.add_argument("--title", help="Required with --body-html")
    parser.add_argument("--hint", default="待本人审阅")
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--overwrite", action="store_true", help="Replace output only after caller has backed it up")
    args = parser.parse_args()

    profile = json.loads(args.profile.read_text(encoding="utf-8"))
    template_path = resolve_template_path(args.profile, profile["template"])
    template = template_path.read_text(encoding="utf-8")
    validate_safe_template(template)

    if args.input:
        title, body = render_markdown(args.input.read_text(encoding="utf-8"), profile)
    else:
        if not args.title:
            parser.error("--body-html requires --title")
        title, body = args.title, args.body_html.read_text(encoding="utf-8")
        validate_safe_fragment(body, label="--body-html")
        parsed = VisibleText()
        parsed.feed(body)
        if not "".join(parsed.parts).strip():
            parser.error("--body-html must contain visible text content.")

    values = {"TITLE": html.escape(title), "PREVIEW_HINT": html.escape(args.hint), "BODY_HTML": body}
    for key in values:
        count = template.count("{{" + key + "}}")
        if key == "TITLE":
            if count < 1:
                parser.error("Template requires at least one placeholder: TITLE")
        elif count != 1:
            parser.error("Template requires exactly one placeholder: " + key)
    result = re.sub(r"\{\{(TITLE|PREVIEW_HINT|BODY_HTML)\}\}", lambda m: values[m[1]], template)
    if args.output.exists() and not args.overwrite:
        parser.error("Output exists; choose a new path or back it up and use --overwrite.")
    args.output.write_text(result, encoding="utf-8")
    print(json.dumps({"output": str(args.output), "title": title, "publication_status": "local-preview-only"}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
