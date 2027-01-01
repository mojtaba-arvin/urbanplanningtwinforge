from __future__ import annotations

import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
CLI = ROOT / "scripts/github-repository-bootstrap/manifest_state.py"
MANIFEST = ROOT / "bootstrap-manifest.json"


class RepositoryAdministrationContractTests(unittest.TestCase):
    def validate(self, document: dict) -> subprocess.CompletedProcess[str]:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "manifest.json"
            path.write_text(json.dumps(document), encoding="utf-8")
            return subprocess.run(
                [sys.executable, str(CLI), "validate", "--manifest", str(path)],
                cwd=ROOT, capture_output=True, text=True, check=False,
            )

    def test_current_manifest_declares_separate_admin_desired_and_observed_state(self):
        manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
        admin = manifest["repository_administration"]
        self.assertEqual(admin["contract_version"], 1)
        self.assertIs(admin["desired"]["allow_auto_merge"], True)
        self.assertIs(admin["desired"]["delete_branch_on_merge"], False)
        self.assertEqual(admin["desired"]["merge_methods"], "PRESERVE_EXISTING")
        self.assertEqual(admin["desired"]["rulesets"], "PRESERVE_EXISTING")
        self.assertEqual(admin["observed"]["status"], "OBSERVED")
        self.assertEqual(
            admin["observed"]["settings"],
            {
                "allow_auto_merge": False,
                "delete_branch_on_merge": False,
                "allow_merge_commit": True,
                "allow_rebase_merge": True,
                "allow_squash_merge": True,
            },
        )
        self.assertEqual(admin["observed"]["rulesets"], "PRESERVED")
        evidence = admin["observed"]["evidence"]
        self.assertEqual(evidence["source_merged_pr_number"], 15)
        self.assertEqual(
            evidence["source_merge_sha"],
            "d7733c3f6b0e5eb0e2f3e4d7f719ef2f97374ace",
        )
        self.assertEqual(
            evidence["audit_request_id"],
            "agent-20270101-urbanplan-repository-admin-audit-0001",
        )
        self.assertEqual(admin["reconciliation"]["status"], "AWAITING_ADMIN_AUTHORIZATION")
        self.assertEqual(admin["reconciliation"]["readback"], "MISMATCH")
        self.assertIs(
            admin["reconciliation"]["terminal_evidence"]["readback_value"], False
        )

    def test_manifest_validation_accepts_admin_contract(self):
        manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
        result = self.validate(manifest)
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_admin_contract_rejects_disabled_auto_merge_desired_state(self):
        manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
        manifest["repository_administration"]["desired"]["allow_auto_merge"] = False
        result = self.validate(manifest)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("repository_administration", result.stderr)

    def test_legacy_manifest_without_admin_contract_remains_valid(self):
        manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
        manifest.pop("repository_administration")
        result = self.validate(manifest)
        self.assertEqual(result.returncode, 0, result.stderr)


if __name__ == "__main__":
    unittest.main()
