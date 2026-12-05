"""Regression tests for MISSION 005 additions.

Run: python -m unittest -v test_mission005.py
No model calls, no provider calls.
"""
import json
import pathlib
import subprocess
import sys
import tempfile
import unittest

HERE = pathlib.Path(__file__).resolve().parent
GUARD = HERE / "dragon_guard.py"


class TestLimitGuard(unittest.TestCase):
    def test_simulate_check_clear(self):
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as td:
            project = pathlib.Path(td)
            (project / "docs" / "dragon").mkdir(parents=True)
            (project / "docs" / "dragon" / "checkpoint.json").write_text("{}", encoding="utf-8")
            sim = subprocess.run([sys.executable, str(GUARD), "simulate", "--project", str(project),
                                  "--mode", "rate_limit"], capture_output=True, text=True)
            self.assertEqual(sim.returncode, 0)
            state = json.loads((project / "docs" / "dragon" / "limits.json").read_text(encoding="utf-8"))
            self.assertTrue(state["simulated"])
            self.assertTrue(state["checkpoint_present"])
            check = subprocess.run([sys.executable, str(GUARD), "check", "--project", str(project)],
                                   capture_output=True, text=True)
            self.assertEqual(check.returncode, 2)
            self.assertIn("BLOCKED", check.stdout)
            clear = subprocess.run([sys.executable, str(GUARD), "clear", "--project", str(project)],
                                   capture_output=True, text=True)
            self.assertEqual(clear.returncode, 0)
            ok = subprocess.run([sys.executable, str(GUARD), "check", "--project", str(project)],
                                capture_output=True, text=True)
            self.assertEqual(ok.returncode, 0)

    def test_exhausted_mode(self):
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as td:
            project = pathlib.Path(td)
            sim = subprocess.run([sys.executable, str(GUARD), "simulate", "--project", str(project),
                                  "--mode", "exhausted"], capture_output=True, text=True)
            self.assertEqual(sim.returncode, 0)
            state = json.loads((project / "docs" / "dragon" / "limits.json").read_text(encoding="utf-8"))
            self.assertEqual(state["mode"], "exhausted")
            self.assertIn("purchase", state["message"])
            subprocess.run([sys.executable, str(GUARD), "clear", "--project", str(project)],
                           capture_output=True, text=True)


if __name__ == "__main__":
    unittest.main()
