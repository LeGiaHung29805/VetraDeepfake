import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "scripts/start.py"


class BranchTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.git("init", "-b", "main")
        self.git("config", "user.name", "Branch Test")
        self.git("config", "user.email", "branch-test@example.invalid")
        self.git("config", "commit.gpgsign", "false")
        self.git("commit", "--allow-empty", "-m", "fixture")
        self.original_main = self.git("rev-parse", "main")
        self.addCleanup(self.tmp.cleanup)

    def git(self, *args):
        return subprocess.check_output(
            ["git", *args], cwd=self.root, text=True, stderr=subprocess.PIPE
        ).strip()

    def start(self, name, *args):
        return subprocess.run(
            [sys.executable, str(SCRIPT), name, *args], cwd=self.root,
            capture_output=True, text=True, check=False
        )

    def test_feature_preserves_main_and_dirty_file(self):
        file = self.root / "draft.txt"
        file.write_text("keep this")
        result = self.start("feature/agent-001-vee")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.git("branch", "--show-current"), "feature/agent-001-vee")
        self.assertEqual(self.git("rev-parse", "main"), self.original_main)
        self.assertEqual(file.read_text(), "keep this")
        self.assertIn("?? draft.txt", self.git("status", "--porcelain"))

    def test_fix_with_version_uses_explicit_base(self):
        self.git("switch", "-c", "release-v1")
        self.git("commit", "--allow-empty", "-m", "release")
        release = self.git("rev-parse", "HEAD")
        self.git("switch", "main")
        result = self.start("fix/backend-v1.2.3-otp", "--base", "release-v1")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.git("rev-parse", "HEAD"), release)
        self.assertEqual(self.git("rev-parse", "main"), self.original_main)

    def test_collision_gets_suffix(self):
        self.git("branch", "feature/agent-vee")
        self.git("branch", "feature/agent-vee-02")
        result = self.start("feature/agent-vee")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.strip(), "feature/agent-vee-03")
        self.assertEqual(self.git("rev-parse", "feature/agent-vee"), self.original_main)

    def test_accepts_experiment_and_defaults_to_develop(self):
        self.git("switch", "-c", "develop")
        self.git("commit", "--allow-empty", "-m", "integration base")
        integration = self.git("rev-parse", "develop")
        self.git("switch", "main")
        result = self.start("experiment/ml-m1-recall")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.git("rev-parse", "HEAD"), integration)

    def test_remote_collision_gets_suffix(self):
        self.git("update-ref", "refs/remotes/origin/docs/frontend-vee-v2", self.original_main)
        result = self.start("docs/frontend-vee-v2")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.strip(), "docs/frontend-vee-v2-02")

    def test_invalid_names_do_not_change_refs(self):
        refs = self.git("show-ref", "--heads")
        for name in ("001-vee", "hotfix/vee", "feature/Upper", "fix/../main", "fix/release/otp", "feature/agent-vee.lock"):
            with self.subTest(name=name):
                self.assertNotEqual(self.start(name).returncode, 0)
                self.assertEqual(self.git("show-ref", "--heads"), refs)
                self.assertEqual(self.git("branch", "--show-current"), "main")

    def test_missing_base_does_not_create_branch(self):
        result = self.start("fix/backend-otp", "--base", "missing")
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(self.git("branch", "--show-current"), "main")
        self.assertEqual(self.git("branch", "--list", "fix/backend-otp"), "")


if __name__ == "__main__":
    unittest.main()
