#!/usr/bin/env python3
import importlib.util
import tempfile
import unittest
from pathlib import Path


MODULE_PATH = Path(__file__).with_name("plan_relationship_delta.py")
SPEC = importlib.util.spec_from_file_location("relationship_planner", MODULE_PATH)
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)


class RelationshipPlannerTest(unittest.TestCase):
    def setUp(self):
        self.tempdir = tempfile.TemporaryDirectory()
        root = Path(self.tempdir.name)
        vault = root / "vault"
        vault.mkdir()
        self.config = {
            "vault_root": str(vault),
            "external_people_dir": str(vault / "people"),
            "candidate_inbox": str(vault / "candidate.md"),
            "person_card_standard": str(vault / "standard.md"),
            "person_card_check": str(root / "person_card_check.py"),
            "source_chain_check": str(root / "source_chain_check.py"),
            "family_routes": {},
            "authorization": {
                "passive_local_write": False,
                "confirmation_ref": "",
            },
        }
        self.delta = {
            "person": "测试人物",
            "date": "2026-09-08",
            "scene": "一次真实交流",
            "actual_presence": True,
            "interaction_level": "重要互动",
            "what_happened": "对方明确分享了一个近况",
            "source": "/vault/source.md",
            "content_ownership": "观察事实",
            "evidence_status": "已确认",
            "sensitivity": "敏感",
        }

    def tearDown(self):
        self.tempdir.cleanup()

    def test_existing_card_needs_authorization(self):
        result = MODULE.plan(self.config, self.delta, "existing")
        self.assertEqual(result["action"], "preview_only")
        self.assertEqual(result["mirror"]["action"], "not_attempted")

    def test_current_request_allows_local_write_only(self):
        result = MODULE.plan(
            self.config, self.delta, "existing", current_request_authorized=True
        )
        self.assertEqual(result["action"], "local_write")
        self.assertEqual(result["mirror"]["action"], "not_attempted")

    def test_persistent_authorization_requires_reference(self):
        self.config["authorization"]["passive_local_write"] = True
        self.assertEqual(MODULE.plan(self.config, self.delta, "existing")["action"], "preview_only")
        self.config["authorization"]["confirmation_ref"] = "confirmed in source"
        self.assertEqual(MODULE.plan(self.config, self.delta, "existing")["action"], "local_write")

    def test_new_or_ambiguous_person_goes_to_candidate_inbox(self):
        self.assertEqual(MODULE.plan(self.config, self.delta, "new")["action"], "candidate_inbox")
        self.assertEqual(MODULE.plan(self.config, self.delta, "ambiguous")["action"], "candidate_inbox")

    def test_duplicate_is_skipped(self):
        key = MODULE.idempotency_key(self.delta)
        result = MODULE.plan(self.config, self.delta, "existing", seen_keys=[key])
        self.assertEqual(result["action"], "skip")
        self.assertEqual(result["reason"], "duplicate")

    def test_absent_or_same_room_only_is_skipped(self):
        absent = dict(self.delta, actual_presence=False)
        self.assertEqual(MODULE.plan(self.config, absent, "existing")["action"], "skip")
        same_room = dict(self.delta, interaction_level="仅同场")
        self.assertEqual(MODULE.plan(self.config, same_room, "existing")["action"], "skip")

    def test_source_is_required(self):
        missing = dict(self.delta, source="")
        with self.assertRaisesRegex(ValueError, "stable archived reference"):
            MODULE.plan(self.config, missing, "existing")

    def test_handoff_delta_with_blank_fields_needs_completion(self):
        handoff = dict(
            self.delta,
            scene="",
            interaction_level="",
            handoff={"return_id": "VR-TEST-001", "to_complete": ["scene", "interaction_level", "actual_presence"]},
        )
        result = MODULE.plan(
            self.config, handoff, "existing", current_request_authorized=True
        )
        self.assertEqual(result["action"], "needs_completion")
        self.assertIn("scene", result["missing"])
        self.assertIn("interaction_level", result["missing"])
        self.assertIn("actual_presence", result["missing"])

    def test_completed_handoff_delta_can_be_written(self):
        completed = dict(self.delta, handoff={"return_id": "VR-TEST-001", "to_complete": []})
        result = MODULE.plan(
            self.config, completed, "existing", current_request_authorized=True
        )
        self.assertEqual(result["action"], "local_write")


if __name__ == "__main__":
    unittest.main()
