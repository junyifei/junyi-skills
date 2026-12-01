#!/usr/bin/env python3
"""Render clean article Markdown or reviewed HTML using an external author profile."""
import argparse
import html
import json
import re
from pathlib import Path
from html.parser import HTMLParser

class VisibleText(HTMLParser):
    def __init__(self):
        super().__init__()
        self.parts = []
    def handle_data(self, data):
        self.parts.append(data)

def render_markdown(source, profile):
    source = source.strip()
    if not source.startswith('# '):
        raise ValueError('Input must start with one article title (# ). Remove frontmatter first.')
    title, _, source = source.partition('\n')
    title = title[2:].strip()
    if not source.strip():
        raise ValueError('Article body is empty.')
    if re.search(r'<|编辑记录|历史存档|^#{1,6} |^\s*[-+>] |^\s*\d+[.)] |```|\[|\||^---\s*$', source, re.M):
        raise ValueError('Input contains metadata, archives or unsupported Markdown. Prepare clean paragraphs, or use reviewed --body-html.')
    output, expected = [], []
    for block in re.split(r'\n\s*\n', source.strip()):
        if block.strip() == '***':
            output.append(profile['divider_html'])
            continue
        plain = block.replace('**', '')
        if '*' in plain or '`' in plain or '_' in plain:
            raise ValueError('Unsupported inline Markdown; preserve it via reviewed --body-html.')
        if block.count('**') % 2:
            raise ValueError('Unbalanced bold markers.')
        rendered = html.escape(block)
        rendered = re.sub(r'\*\*(.*?)\*\*', lambda m: '<strong style="' + html.escape(profile['strong_style'], quote=True) + '">' + m[1] + '</strong>', rendered, flags=re.S)
        output.append('<p style="' + html.escape(profile['paragraph_style'], quote=True) + '">' + rendered + '</p>')
        expected.append(plain)
    body = ''.join(output)
    parsed = VisibleText()
    parsed.feed(body)
    normalize = lambda s: re.sub(r'\s+', '', s)
    if normalize(''.join(parsed.parts)) != normalize(''.join(expected)):
        raise ValueError('Rendered body does not match input.')
    return title, body

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--profile', type=Path, required=True)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument('--input', type=Path, help='Clean Markdown: # title, paragraphs, **bold**, *** dividers only')
    group.add_argument('--body-html', type=Path, help='Reviewed HTML fragment, with inline styles; no scripts or page wrapper')
    parser.add_argument('--title', help='Required with --body-html')
    parser.add_argument('--hint', default='待本人审阅')
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--overwrite', action='store_true', help='Replace output only after caller has backed it up')
    args = parser.parse_args()
    profile = json.loads(args.profile.read_text())
    template = (args.profile.parent / profile['template']).read_text()
    if args.input:
        title, body = render_markdown(args.input.read_text(), profile)
    else:
        if not args.title:
            parser.error('--body-html requires --title')
        title, body = args.title, args.body_html.read_text()
        if re.search(r'<(?:script|html|body|head)\b|\son\w+\s*=|javascript:', body, re.I):
            parser.error('Body HTML must be a non-executable article fragment.')
    values = {'TITLE': html.escape(title), 'PREVIEW_HINT': html.escape(args.hint), 'BODY_HTML': body}
    for key in values:
        if template.count('{{' + key + '}}') != 1:
            parser.error('Template requires exactly one placeholder: ' + key)
    result = re.sub(r'\{\{(TITLE|PREVIEW_HINT|BODY_HTML)\}\}', lambda m: values[m[1]], template)
    if args.output.exists() and not args.overwrite:
        parser.error('Output exists; choose a new path or back it up and use --overwrite.')
    args.output.write_text(result)
    print(json.dumps({'output': str(args.output), 'title': title, 'publication_status': 'local-preview-only'}, ensure_ascii=False))

if __name__ == '__main__':
    main()
