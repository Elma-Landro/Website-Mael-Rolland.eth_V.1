#!/usr/bin/env python3
"""Regression checks for the documentary v116 applicator and CLI."""
import hashlib
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "scripts"))
import make_v116_apply_documentary_revision as maker  # noqa: E402


class V116ReproducibilityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.source = maker.SOURCE.read_bytes()
        cls.target = maker.TARGET.read_bytes()
        cls.delta = maker.DELTA.read_bytes()

    def cli(self, *args):
        return subprocess.run(
            [sys.executable, str(REPO / "scripts/make_v116_apply_documentary_revision.py"), *args],
            cwd=REPO, check=False, capture_output=True, text=True,
        )

    def test_exact_bytes_and_no_changes_to_source(self):
        output = maker.apply_revision(self.source, self.delta)
        self.assertEqual(output, self.target)
        self.assertEqual(hashlib.sha256(output).hexdigest(), maker.TARGET_SHA)
        self.assertEqual(maker.SOURCE.read_bytes(), self.source)

    def test_hash_preconditions(self):
        with self.assertRaisesRegex(ValueError, "source SHA-256"):
            maker.apply_revision(self.source + b"\n", self.delta)
        with self.assertRaisesRegex(ValueError, "delta SHA-256"):
            maker.apply_revision(self.source, self.delta + b"\n")

    def test_cli_writes_nothing_in_dry_run_and_replays_to_fresh_file(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "v116.json"
            dry = self.cli("--dry-run", "--output", str(output))
            self.assertEqual(dry.returncode, 0, dry.stderr)
            self.assertFalse(output.exists())
            generated = self.cli("--output", str(output))
            self.assertEqual(generated.returncode, 0, generated.stderr)
            self.assertEqual(output.read_bytes(), self.target)
            again = self.cli("--output", str(output))
            self.assertEqual(again.returncode, 0, again.stderr)
            self.assertIn("byte-identical", again.stdout)

    def test_cli_refuses_overwriting_unrelated_output(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "v116.json"
            output.write_bytes(b"unrelated data")
            rejected = self.cli("--output", str(output))
            self.assertNotEqual(rejected.returncode, 0)
            self.assertIn("refusing to overwrite", rejected.stderr)
            self.assertEqual(output.read_bytes(), b"unrelated data")

    def test_cli_refuses_overwriting_source(self):
        rejected = self.cli("--output", str(maker.SOURCE))
        self.assertNotEqual(rejected.returncode, 0)
        self.assertIn("refusing to overwrite an input", rejected.stderr)
        self.assertEqual(maker.SOURCE.read_bytes(), self.source)


if __name__ == "__main__":
    unittest.main()
