"""Regression tests for MISSION 003 hardening.

Run: python -m unittest -v test_mission003.py
No model calls.
"""
import pathlib
import sys
import tempfile
import unittest

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import dragon_checkpoint as C  # noqa: E402


def args(**kw):
    base = dict(objective=None, milestone=None, status=None, note=None, next=[],
                blocker=[], completed=[], decision=[], constraint=[], test=[], watch=[])
    base.update(kw)
    return type("A", (), base)()


class TestCheckpointDone(unittest.TestCase):
    def test_done_clears_completed_next_action(self):
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as td:
            project = pathlib.Path(td)
            C.cmd_save(project, args(milestone="M1", status="IN_PROGRESS", next=["fix bug"]))
            self.assertEqual(C.load(project)["next_actions"], ["fix bug"])
            C.cmd_save(project, args(milestone="M2", status="DONE"))
            data = C.load(project)
            self.assertEqual(data["next_actions"], [])
            self.assertIn("M2", data["milestone"])
            self.assertEqual(data["revision"], 2)

    def test_explicit_next_replaces_old_next(self):
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as td:
            project = pathlib.Path(td)
            C.cmd_save(project, args(status="IN_PROGRESS", next=["first"]))
            C.cmd_save(project, args(status="IN_PROGRESS", next=["second"]))
            self.assertEqual(C.load(project)["next_actions"], ["second"])


if __name__ == "__main__":
    unittest.main()
