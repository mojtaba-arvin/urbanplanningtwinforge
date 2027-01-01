"""Regression tests for the destination-owned branch-policy attestation."""

import hashlib
import json
from pathlib import Path
import unittest


ROOT = Path(__file__).resolve().parents[1]
EXPECTED_BOUND_FILES = {
    ".agents/skills/branch-naming/SKILL.md",
    ".codex/hooks.json",
    ".github/hooks/branch-name-enforcement.json",
    ".github/workflows/branch-name-enforcement.yml",
    "docs/architecture/branch-naming-agent-enforcement.md",
    "docs/branch-naming-policy.md",
    "docs/migrations/1.0.0-branch-naming.md",
    "scripts/agent_branch_name_hook.py",
    "scripts/check_branch_name.py",
    "scripts/enforce_branch_name.py",
    "scripts/github-repository-bootstrap/pending_actions.py",
}


class BranchPolicyAttestationTests(unittest.TestCase):
    def test_attestation_binds_exact_present_branch_policy_files(self):
        attestation = json.loads(
            (ROOT / ".github/branch-policy.json").read_text(encoding="utf-8")
        )

        self.assertEqual(
            set(attestation),
            {
                "schema_version",
                "branch_pattern",
                "preferred_branch_template",
                "validator",
                "bound_files",
            },
        )
        self.assertEqual(attestation["schema_version"], 1)
        self.assertEqual(
            attestation["preferred_branch_template"], "feat/issue-{issue_number}"
        )
        self.assertEqual(set(attestation["bound_files"]), EXPECTED_BOUND_FILES)

        validator = attestation["validator"]
        self.assertEqual(validator["path"], "scripts/check_branch_name.py")
        self.assertEqual(
            validator["sha256"], attestation["bound_files"][validator["path"]]
        )

        for path, expected_sha256 in sorted(attestation["bound_files"].items()):
            with self.subTest(path=path):
                actual_sha256 = hashlib.sha256((ROOT / path).read_bytes()).hexdigest()
                self.assertEqual(actual_sha256, expected_sha256)


if __name__ == "__main__":
    unittest.main()
