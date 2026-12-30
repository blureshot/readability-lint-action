import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class Tests(unittest.TestCase):
    def run_file(self, data, expected, ext="md", options=()):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / ("sample input." + ext)
            path.write_text(data, encoding="utf8")
            out = Path(tmp) / "outputs"
            result = subprocess.run(
                [sys.executable, str(ROOT / "check.py"), *options, str(path)],
                check=False,
                capture_output=True,
                text=True,
                env={**os.environ, "GITHUB_OUTPUT": str(out)},
            )
            self.assertEqual(
                result.returncode, int(bool(expected)), result.stdout + result.stderr
            )
            self.assertEqual(out.read_text().strip(), f"errors={expected}")

    def test_valid(self):
        self.run_file((ROOT / "tests/sample.md").read_text(), 0)

    def test_empty(self):
        self.run_file("", 1)

    def test_length(self):
        self.run_file(
            "cat cat cat cat cat cat cat cat cat cat cat cat cat cat cat cat cat cat cat cat cat cat cat cat cat cat ",
            1,
            options=[],
        )

    def test_grade(self):
        self.run_file("The cat sat on the mat.", 1, options=["--max-grade", "-10"])

    def test_ease(self):
        self.run_file("The cat sat.", 1, options=["--min-ease", "150"])

    def test_code(self):
        self.run_file(
            "# Title\n```\nlong long long long long long long long long long long long long long long long long long long long long long long long long long long long long long long long long long long long long long long long \n```\nA dog ran.",
            0,
            options=[],
        )

    def test_link(self):
        self.run_file("A [cat](https://example.org) ran.", 0, options=[])
