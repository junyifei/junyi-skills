#!/usr/bin/env python3
"""Validate and route one relationship delta without mutating any data."""

import argparse
import hashlib
import json
from pathlib import Path


REQUIRED_CONFIG = {
    "vault_root",
    "external_people_dir",
    "candidate_inbox",
    "person_card_standard",
    "person_card_check",
    "source_chain_check",
    "family_routes",
    "authorization",
}
REQUIRED_DELTA = {
    "person",
    "date",
    "scene",
    "actual_presence",
    "interaction_level",
    "what_happened",
    "source",
    "content_ownership",
    "evidence_status",
    "sensitivity",
}
MEANINGFUL_FIELDS = {
    "what_happened",
    "person_explicit_expression",
    "junyi_explicit_expression",
    "significant_goodwill",
    "explicit_commitment",
    "request_or_boundary",
    "milestone_candidate",
}


def load_json(path):
    return json.loads(Path(path).expanduser().read_text(encoding="utf-8"))


def validate_config(config):
    missing = sorted(REQUIRED_CONFIG - set(config))
    if missing:
        raise ValueError("missing config fields: " + ", ".join(missing))
    authorization = config["authorization"]
    if not isinstance(authorization, dict):
        raise ValueError("authorization must be an object")
    if not isinstance(authorization.get("passive_local_write"), bool):
        raise ValueError("authorization.passive_local_write must be boolean")
    if "confirmation_ref" not in authorization:
        raise ValueError("missing authorization.confirmation_ref")
    vault = Path(config["vault_root"]).expanduser().resolve()
    for key in ("external_people_dir", "candidate_inbox", "person_card_standard"):
        target = Path(config[key]).expanduser().resolve()
        if target != vault and vault not in target.parents:
            raise ValueError(f"{key} must be inside vault_root")


def validate_delta(delta):
    missing = sorted(REQUIRED_DELTA - set(delta))
    if missing:
        raise ValueError("missing delta fields: " + ", ".join(missing))
    if not str(delta["source"]).strip():
        raise ValueError("source must be a stable archived reference")


def incomplete_fields(delta):
    # 回流脚本转交的增量包会把待补字段留空并列在 handoff.to_complete；
    # 字段补齐前不允许进入任何写入路由。
    missing = [
        key for key in sorted(REQUIRED_DELTA)
        if delta.get(key) is None or (isinstance(delta.get(key), str) and not delta[key].strip())
    ]
    handoff = delta.get("handoff")
    if isinstance(handoff, dict):
        missing += [key for key in handoff.get("to_complete") or [] if key not in missing]
    return missing


def idempotency_key(delta):
    raw = "\n".join(
        str(delta.get(key, "")).strip()
        for key in ("person", "date", "scene", "what_happened", "source")
    )
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()


def plan(config, delta, card_status, current_request_authorized=False, seen_keys=()):
    validate_config(config)
    validate_delta(delta)
    key = idempotency_key(delta)
    mirror = {"action": "not_attempted", "reason": "separate authorization required"}

    missing = incomplete_fields(delta)
    if missing:
        return {
            "action": "needs_completion",
            "reason": "delta fields must be completed from the original source before planning",
            "missing": missing,
            "idempotency_key": key,
            "mirror": mirror,
        }

    if key in set(seen_keys):
        return {"action": "skip", "reason": "duplicate", "idempotency_key": key, "mirror": mirror}
    if delta["actual_presence"] is False:
        return {"action": "skip", "reason": "not an actual participant", "idempotency_key": key, "mirror": mirror}
    if delta["interaction_level"] == "仅同场" and not any(
        str(delta.get(field, "")).strip() for field in MEANINGFUL_FIELDS - {"what_happened"}
    ):
        return {"action": "skip", "reason": "same room without substantive interaction", "idempotency_key": key, "mirror": mirror}
    if card_status in {"new", "ambiguous"}:
        return {
            "action": "candidate_inbox",
            "reason": "new or ambiguous identity",
            "idempotency_key": key,
            "mirror": mirror,
        }
    if card_status != "existing":
        raise ValueError("card_status must be existing, new, or ambiguous")

    authorization = config["authorization"]
    persistent = authorization["passive_local_write"] and bool(
        str(authorization.get("confirmation_ref", "")).strip()
    )
    if current_request_authorized or persistent:
        return {
            "action": "local_write",
            "reason": "existing card with stable source and valid local authorization",
            "idempotency_key": key,
            "mirror": mirror,
        }
    return {
        "action": "preview_only",
        "reason": "local write authorization is not established",
        "idempotency_key": key,
        "mirror": mirror,
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", required=True)
    parser.add_argument("--delta", required=True)
    parser.add_argument("--card-status", required=True)
    parser.add_argument("--current-request-authorized", action="store_true")
    parser.add_argument("--seen-key", action="append", default=[])
    args = parser.parse_args()
    result = plan(
        load_json(args.config),
        load_json(args.delta),
        args.card_status,
        current_request_authorized=args.current_request_authorized,
        seen_keys=args.seen_key,
    )
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
