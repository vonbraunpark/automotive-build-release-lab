import importlib.util
from pathlib import Path
import tempfile
import unittest


TOOL_PATH = Path(__file__).resolve().parents[1] / "tools/release-baseline.py"
SPEC = importlib.util.spec_from_file_location("release_baseline", TOOL_PATH)
release_baseline = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(release_baseline)


class ReleaseBaselineTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp_dir.cleanup)

        self.candidate = Path(self.temp_dir.name) / "candidate"
        self.candidate.mkdir()
        self.asset = self.candidate / "service.bin"
        self.asset.write_bytes(b"sample release artifact")

        self.commit = "a" * 40
        self.version = "0.1.0"
        self.baseline = release_baseline.create_baseline(
            self.candidate, self.commit, self.version
        )
        self.approval = release_baseline.create_approval(
            self.baseline, "local-reviewer"
        )

    def verify(self, approval=None, commit=None, version=None):
        release_baseline.verify_release(
            candidate=self.candidate,
            baseline=self.baseline,
            approval=self.approval if approval is None else approval,
            commit=self.commit if commit is None else commit,
            version=self.version if version is None else version,
        )

    def test_matching_approval_passes(self):
        self.verify()

    def test_missing_approval_is_blocked(self):
        with self.assertRaisesRegex(ValueError, "approval missing"):
            self.verify(approval={})

    def test_rejected_approval_is_blocked(self):
        rejected = dict(self.approval, decision="rejected")
        with self.assertRaisesRegex(ValueError, "approval missing"):
            self.verify(approval=rejected)

    def test_commit_mismatch_is_blocked(self):
        with self.assertRaisesRegex(ValueError, "commit mismatch"):
            self.verify(commit="b" * 40)

    def test_version_mismatch_is_blocked(self):
        with self.assertRaisesRegex(ValueError, "version mismatch"):
            self.verify(version="0.2.0")

    def test_modified_artifact_is_blocked(self):
        self.asset.write_bytes(b"changed artifact")
        with self.assertRaisesRegex(ValueError, "do not match baseline"):
            self.verify()

    def test_missing_artifact_is_blocked(self):
        self.asset.unlink()
        with self.assertRaisesRegex(ValueError, "candidate is empty"):
            self.verify()

    def test_extra_artifact_is_blocked(self):
        (self.candidate / "extra.bin").write_bytes(b"unexpected")
        with self.assertRaisesRegex(ValueError, "do not match baseline"):
            self.verify()

    def test_changed_baseline_is_blocked(self):
        self.baseline["files"]["service.bin"] = "0" * 64
        with self.assertRaisesRegex(ValueError, "baseline has changed"):
            self.verify()

    def test_symlink_is_blocked(self):
        link = self.candidate / "linked.bin"
        link.symlink_to(self.asset)
        with self.assertRaisesRegex(ValueError, "symbolic links"):
            self.verify()


if __name__ == "__main__":
    unittest.main()
