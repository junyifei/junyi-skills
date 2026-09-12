#!/usr/bin/env python3
import importlib.util
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("validator", HERE / "validate_orchestrated_handoff.py")
validator = importlib.util.module_from_spec(spec)
assert spec.loader
spec.loader.exec_module(validator)


def fixture():
    return {
        "handoff_version": "2.6", "workflow_mode": "orchestrated_mode", "task_stage": "draft",
        "requested_output": "candidate", "authorized_samples": [],
        "angle_status": "user-confirmed", "framework_status": "user-confirmed",
        "edit_scope": {"allowed": ["all"], "locked": []}, "privacy_and_publishing_rules": [], "unresolved_blockers": [],
        "content_lock": {"lock_id": "x", "schema_version": "2.6", "status": "user-confirmed", "ref": None, "sha256": None,
            "payload": {"content_job": "trust", "content_type": "judgment", "domain_context": "general", "article_format": "longform", "special_form": "none", "material_readiness": {"status": "sufficient"}}},
    }


class HandoffTests(unittest.TestCase):
    def test_valid_payload(self): validator.validate(fixture())
    def test_valid_ref(self):
        x=fixture(); x["content_lock"].update(payload=None, ref="authorized/lock.json", sha256="abc"); validator.validate(x)
    def test_missing_required(self):
        x=fixture(); x.pop("requested_output")
        with self.assertRaises(validator.HandoffError): validator.validate(x)
    def test_payload_ref_exclusive(self):
        x=fixture(); x["content_lock"].update(ref="x", sha256="abc")
        with self.assertRaises(validator.HandoffError): validator.validate(x)
    def test_duplicate_route_rejected(self):
        x=fixture(); x["content_type"]="judgment"
        with self.assertRaises(validator.HandoffError): validator.validate(x)
    def test_local_edit_scope_required(self):
        x=fixture(); x["task_stage"]="local-edit"; x["edit_scope"]={"allowed":[],"locked":[]}
        with self.assertRaises(validator.HandoffError): validator.validate(x)
    def test_version_rejected(self):
        x=fixture(); x["handoff_version"]="2.7"
        with self.assertRaises(validator.HandoffError): validator.validate(x)
    def test_candidate_stops_at_outline(self):
        x=fixture(); x["angle_status"]="candidate"
        self.assertEqual(validator.execution_decision(x), "outline-only")
    def test_blocker_stops_execution(self):
        x=fixture(); x["unresolved_blockers"]=["missing consent"]
        self.assertEqual(validator.execution_decision(x), "blocked")


if __name__ == "__main__": unittest.main()
