"""Runs tests/admin_js_test.js under Node so the Python suite covers the
admin page logic too. Skipped (not failed) when Node is not installed."""
import pathlib
import shutil
import subprocess
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
SCRIPT = ROOT / "tests" / "admin_js_test.js"


class AdminJsTests(unittest.TestCase):
    def test_node_suite_passes(self):
        if not (ROOT / "site" / "assets" / "js" / "admin.js").exists():
            self.skipTest("admin page is not part of this build")
        node = shutil.which("node")
        if not node:
            self.skipTest("node not installed")
        result = subprocess.run(
            [node, str(SCRIPT)],
            cwd=str(ROOT), capture_output=True, text=True, timeout=60
        )
        self.assertEqual(
            result.returncode, 0,
            "admin.js checks failed:\n" + (result.stdout or "") + (result.stderr or "")
        )


if __name__ == "__main__":
    unittest.main()
