#!/usr/bin/env python3
"""Offline validator for the public 2.6 orchestrated handoff."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

ROUTE_FIELDS = {"content_job", "content_type", "domain_context", "article_format", "special_form", "material_readiness"}
STAGES = {"outline", "draft", "continue", "local-edit", "final-review", "title-check", "image-plan"}
CONFIRM = {"candidate", "confirmed_in_current_request", "user-confirmed", "waived_by_user_current_request"}


class HandoffError(ValueError):
    pass


def validate(data: dict) -> None:
    required = {"handoff_version", "workflow_mode", "task_stage", "requested_output", "content_lock", "authorized_samples", "angle_status", "framework_status", "edit_scope", "privacy_and_publishing_rules", "unresolved_blockers"}
    missing = required - data.keys()
    if missing:
        raise HandoffError(f"missing top-level fields: {sorted(missing)}")
    duplicates = ROUTE_FIELDS & data.keys()
    if duplicates:
        raise HandoffError(f"duplicated authoritative route fields: {sorted(duplicates)}")
    if data["handoff_version"] != "2.6" or data["workflow_mode"] != "orchestrated_mode":
        raise HandoffError("unsupported handoff version or workflow mode")
    if data["task_stage"] not in STAGES:
        raise HandoffError(f"unknown task_stage: {data['task_stage']}")
    if data["angle_status"] not in CONFIRM or data["framework_status"] not in CONFIRM:
        raise HandoffError("unknown confirmation status")

    wrapper = data["content_lock"]
    if not isinstance(wrapper, dict):
        raise HandoffError("content_lock must be an object")
    if not wrapper.get("lock_id") or wrapper.get("schema_version") != "2.6":
        raise HandoffError("invalid lock id or schema version")
    payload, ref = wrapper.get("payload"), wrapper.get("ref")
    if bool(payload) == bool(ref):
        raise HandoffError("content_lock requires exactly one of payload or ref")
    if ref and not wrapper.get("sha256"):
        raise HandoffError("ref requires sha256")
    if payload:
        for field in ROUTE_FIELDS:
            if field not in payload:
                raise HandoffError(f"content lock payload missing {field}")
        readiness = payload.get("material_readiness", {}).get("status")
        if readiness not in {"sufficient", "partial", "insufficient"}:
            raise HandoffError("invalid material_readiness status")

    scope = data["edit_scope"]
    if data["task_stage"] == "local-edit" and (not scope.get("allowed") or "locked" not in scope):
        raise HandoffError("local-edit requires allowed and locked scopes")


def execution_decision(data: dict) -> str:
    """Return the allowed execution envelope after structural validation."""
    validate(data)
    if data["unresolved_blockers"]:
        return "blocked"
    if data["angle_status"] == "candidate" or data["framework_status"] == "candidate":
        return "outline-only"
    payload = data["content_lock"].get("payload")
    if payload:
        readiness = payload["material_readiness"]["status"]
        if readiness == "insufficient":
            return "blocked"
        if readiness == "partial":
            return "limited-only"
    return "execute-requested-stage"


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("input", type=Path)
    args = parser.parse_args()
    try:
        validate(json.loads(args.input.read_text(encoding="utf-8")))
    except (HandoffError, json.JSONDecodeError) as exc:
        print(json.dumps({"ok": False, "error": str(exc)}, ensure_ascii=False))
        return 1
    print(json.dumps({"ok": True, "execution_decision": execution_decision(json.loads(args.input.read_text(encoding="utf-8")))}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
