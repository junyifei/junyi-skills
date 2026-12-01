#!/usr/bin/env python3
"""Safe, create-only initializer for junyi-workbench-starter (stdlib only).

Enforces:
- Target root must be non-existent or completely empty (no symlinks along path).
- Strict file allowlist: USER.md, CLAUDE.md, AGENTS.md, 00｜工作台入口.md, plus
  3-6 single-segment top-level folders and exactly 1 active project README.md.
- Preview step outputs deterministic plan_sha256 bound to normalized plan + root.
- Apply step verifies --confirm-sha256, re-checks empty root, writes via open("x"),
  verifies UTF-8 / no U+FFFD, and rolls back ONLY items created in this run on failure.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
from pathlib import Path


REQUIRED_ROOT_FILES = ("USER.md", "CLAUDE.md", "AGENTS.md", "00｜工作台入口.md")


def validate_segment(name: object, label: str) -> str:
    if not isinstance(name, str) or not name.strip():
        raise ValueError(f"{label} must be a non-empty string")
    value = name.strip()
    if "/" in value or "\\" in value or value in {".", ".."} or ".." in value:
        raise ValueError(f"{label} must be a single safe folder name: {value!r}")
    if value.startswith("."):
        raise ValueError(f"{label} must not start with '.': {value!r}")
    return value


def validate_text_content(content: object, label: str) -> str:
    if not isinstance(content, str) or not content.strip():
        raise ValueError(f"{label} must be a non-empty UTF-8 string")
    if "\ufffd" in content:
        raise ValueError(f"{label} contains U+FFFD replacement characters")
    return content.rstrip() + "\n"


def check_target_not_symlink(target_root: Path) -> None:
    if target_root.is_symlink():
        raise ValueError(f"Target root must not be a symlink: {target_root}")


def ensure_empty_or_new_root(target_root: Path) -> Path:
    expanded = target_root.expanduser()
    check_target_not_symlink(expanded)
    resolved = expanded.parent.resolve() / expanded.name
    check_target_not_symlink(resolved)
    if resolved.exists():
        if not resolved.is_dir():
            raise ValueError(f"Target root exists and is not a directory: {resolved}")
        existing = sorted(p.name for p in resolved.iterdir())
        if existing:
            sample = ", ".join(existing[:5])
            raise ValueError(
                f"Target root is not empty ({len(existing)} existing item(s): {sample}). "
                "Refusing to initialize in a non-empty folder; choose a new directory or use junyi-vault diagnostic mode."
            )
    return resolved


def normalize_and_validate_plan(raw_plan: dict) -> dict:
    if not isinstance(raw_plan, dict):
        raise ValueError("Plan root must be a JSON object")
    extra_top_keys = set(raw_plan) - {"top_folders", "project", "files"}
    if extra_top_keys:
        raise ValueError(f"Disallowed top-level plan keys: {sorted(extra_top_keys)}")

    raw_folders = raw_plan.get("top_folders")
    if not isinstance(raw_folders, list) or not (3 <= len(raw_folders) <= 6):
        raise ValueError("top_folders must be a list of 3 to 6 folder names")
    top_folders = [validate_segment(f, "top_folders item") for f in raw_folders]
    if len(set(top_folders)) != len(top_folders):
        raise ValueError("top_folders contains duplicate names")

    raw_files = raw_plan.get("files")
    if not isinstance(raw_files, dict) or set(raw_files) != set(REQUIRED_ROOT_FILES):
        raise ValueError(f"files keys must be exact allowlist: {list(REQUIRED_ROOT_FILES)}")
    files = {key: validate_text_content(raw_files[key], f"files[{key}]") for key in REQUIRED_ROOT_FILES}

    raw_project = raw_plan.get("project")
    if not isinstance(raw_project, dict):
        raise ValueError("project must be an object")
    extra_proj_keys = set(raw_project) - {"top_folder", "slug", "readme_content"}
    if extra_proj_keys:
        raise ValueError(f"Disallowed project keys: {sorted(extra_proj_keys)}")
    proj_top = validate_segment(raw_project.get("top_folder"), "project.top_folder")
    if proj_top not in top_folders:
        raise ValueError(f"project.top_folder {proj_top!r} must be one of top_folders")
    proj_slug = validate_segment(raw_project.get("slug"), "project.slug")
    proj_readme = validate_text_content(raw_project.get("readme_content"), "project.readme_content")

    return {
        "top_folders": top_folders,
        "project": {
            "top_folder": proj_top,
            "slug": proj_slug,
            "readme_content": proj_readme,
        },
        "files": files,
    }


def compute_plan_sha256(normalized_plan: dict, resolved_root: Path) -> str:
    payload = json.dumps(
        {"root": str(resolved_root), "plan": normalized_plan},
        ensure_ascii=False,
        sort_keys=True,
        separators=(",", ":"),
    ).encode("utf-8")
    return hashlib.sha256(payload).hexdigest()


def preview_plan(plan_path: Path, target_root: Path) -> tuple[dict, Path, str]:
    resolved_root = ensure_empty_or_new_root(target_root)
    raw = json.loads(plan_path.read_text(encoding="utf-8"))
    normalized = normalize_and_validate_plan(raw)
    digest = compute_plan_sha256(normalized, resolved_root)
    return normalized, resolved_root, digest


def apply_plan(plan_path: Path, target_root: Path, confirm_sha256: str) -> dict:
    normalized, resolved_root, digest = preview_plan(plan_path, target_root)
    if confirm_sha256.strip().lower() != digest.lower():
        raise ValueError(
            f"Confirmation hash mismatch: expected {digest}, got {confirm_sha256.strip()}. "
            "Re-run preview and obtain fresh user confirmation."
        )

    created_files: list[Path] = []
    created_dirs: list[Path] = []

    def mkdir_tracked(path: Path) -> None:
        missing: list[Path] = []
        cur = path
        while not cur.exists():
            missing.append(cur)
            cur = cur.parent
        for d in reversed(missing):
            os.mkdir(d)
            created_dirs.append(d)

    def write_exclusive(rel_path: str, content: str) -> None:
        dest = (resolved_root / rel_path).resolve()
        try:
            dest.relative_to(resolved_root)
        except ValueError as exc:
            raise ValueError(f"Path escapes target root: {rel_path}") from exc
        with open(dest, "x", encoding="utf-8") as fh:
            fh.write(content)
        created_files.append(dest)

    try:
        mkdir_tracked(resolved_root)
        for folder in normalized["top_folders"]:
            mkdir_tracked(resolved_root / folder)

        proj = normalized["project"]
        proj_dir = resolved_root / proj["top_folder"] / proj["slug"]
        mkdir_tracked(proj_dir)

        for filename in REQUIRED_ROOT_FILES:
            write_exclusive(filename, normalized["files"][filename])

        proj_readme_rel = f"{proj['top_folder']}/{proj['slug']}/README.md"
        write_exclusive(proj_readme_rel, proj["readme_content"])

        # Read-back verification
        for fpath in created_files:
            text = fpath.read_text(encoding="utf-8")
            if "\ufffd" in text or not text.strip():
                raise ValueError(f"Read-back verification failed for {fpath.name}")
    except Exception:
        for fpath in reversed(created_files):
            try:
                if fpath.is_file() and not fpath.is_symlink():
                    fpath.unlink()
            except OSError:
                pass
        for dpath in reversed(created_dirs):
            try:
                if dpath.is_dir() and not dpath.is_symlink() and not any(dpath.iterdir()):
                    dpath.rmdir()
            except OSError:
                pass
        raise

    return {
        "status": "applied",
        "root": str(resolved_root),
        "plan_sha256": digest,
        "created_directories": [str(p.relative_to(resolved_root)) or "." for p in created_dirs],
        "created_files": [str(p.relative_to(resolved_root)) for p in created_files],
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)

    p_prev = sub.add_parser("preview", help="Validate empty root + allowlisted plan and print plan_sha256")
    p_prev.add_argument("--plan", type=Path, required=True)
    p_prev.add_argument("--root", type=Path, required=True)

    p_app = sub.add_parser("apply", help="Exclusively create workbench files after verifying --confirm-sha256")
    p_app.add_argument("--plan", type=Path, required=True)
    p_app.add_argument("--root", type=Path, required=True)
    p_app.add_argument("--confirm-sha256", required=True)

    args = parser.parse_args()
    try:
        if args.command == "preview":
            normalized, resolved_root, digest = preview_plan(args.plan, args.root)
            proj = normalized["project"]
            summary = {
                "status": "preview_ready",
                "root": str(resolved_root),
                "plan_sha256": digest,
                "top_folders": normalized["top_folders"],
                "files_to_create": list(REQUIRED_ROOT_FILES) + [f"{proj['top_folder']}/{proj['slug']}/README.md"],
            }
            print(json.dumps(summary, ensure_ascii=False, indent=2))
        else:
            result = apply_plan(args.plan, args.root, args.confirm_sha256)
            print(json.dumps(result, ensure_ascii=False, indent=2))
    except (OSError, UnicodeError, ValueError, json.JSONDecodeError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
