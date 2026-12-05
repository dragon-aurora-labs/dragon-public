"""Regression tests for MISSION 004 runtime additions.

Run: python -m unittest -v test_mission004.py
No model calls; knowledge indexing is tested for file selection/chunking only.
"""
import pathlib
import sys
import tempfile
import unittest
from unittest import mock

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import dragon_knowledge as K  # noqa: E402
import dragon_router as R  # noqa: E402
import dragon_parallel as P  # noqa: E402


class TestKnowledgeSelection(unittest.TestCase):
    def test_secret_and_state_excluded(self):
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as td:
            root = pathlib.Path(td)
            (root / "docs").mkdir()
            (root / "secrets").mkdir()
            (root / "docs" / "database.md").write_text("postgres migration index\n", encoding="utf-8")
            (root / "secrets" / ".env").write_text("TOKEN=not-real\n", encoding="utf-8")
            (root / "docs" / "dragon").mkdir()
            (root / "docs" / "dragon" / "checkpoint.json").write_text('{"objective":"x"}\n', encoding="utf-8")
            (root / "key.pem").write_text("-----BEGIN PRIVATE KEY-----\n", encoding="utf-8")
            rows = K.candidates(root, 100)
            paths = {p.relative_to(root).as_posix() for p, _ in rows}
            self.assertEqual(paths, {"docs/database.md"})

    def test_chunk_bounds(self):
        text = "\n".join(str(i) for i in range(150))
        parts = K.chunks(text, size=70, overlap=10)
        self.assertTrue(parts)
        self.assertEqual(parts[0][0], 1)
        self.assertEqual(parts[-1][2].splitlines()[-1], "149")


class TestRouter(unittest.TestCase):
    def test_classification(self):
        self.assertEqual(R.classify("Build a premium landing page with motion")["task"], "frontend")
        self.assertEqual(R.classify("Investigate a security vulnerability in auth")["task"], "security")

    def test_profiles_complete(self):
        self.assertEqual(len(R.PROFILES), 18)
        for name, p in R.PROFILES.items():
            self.assertTrue(p["agents"], name)
            self.assertTrue(p["skills"], name)
            self.assertTrue(p["gates"], name)

    def test_ready_and_blocked(self):
        avail = {
            "agents": set(R.PROFILES["frontend"]["agents"]),
            "skills": {s: True for s in R.PROFILES["frontend"]["skills"]},
            "tools": {t: True for t in R.PROFILES["frontend"]["tools"]},
            "mcp": {"playwright_mcp", "chrome_devtools"},
            "registry": {},
        }
        out = R.recommend("frontend", None, avail)
        self.assertEqual(out["status"], "READY")
        self.assertEqual(out["tools"][0]["status"], "READY")
        blocked = R.recommend("ai", None, avail)
        self.assertEqual(blocked["status"], "PARTIAL")
        self.assertTrue(any("promptfoo" in f for f in blocked["fallbacks"]))


class TestParallel(unittest.TestCase):
    def setUp(self):
        self.agents = {"dragon3-reviewer", "dragon3-security", "dragon3-qa", "dragon3-go"}
        self.patch = mock.patch.object(P, "known_agents", return_value=self.agents)
        self.patch.start()

    def tearDown(self):
        self.patch.stop()

    def test_batches_and_conflict(self):
        valid = [
            {"id": "a", "agent": "dragon3-reviewer", "read_only": True, "files": ["src/a.js"]},
            {"id": "b", "agent": "dragon3-security", "read_only": True, "files": ["src/b.js"]},
            {"id": "c", "agent": "dragon3-qa", "read_only": True, "depends_on": ["a", "b"]},
            {"id": "d", "agent": "dragon3-go", "read_only": False, "depends_on": ["c"]},
        ]
        out = P.plan(valid, 3)
        self.assertEqual(out["status"], "PASS")
        self.assertEqual(out["batches"][0]["mode"], "parallel")
        self.assertEqual(out["batches"][-1]["mode"], "sequential")
        conflict = [
            {"id": "a", "agent": "dragon3-reviewer", "read_only": True, "files": ["x.js"]},
            {"id": "b", "agent": "dragon3-security", "read_only": True, "files": ["x.js"]},
        ]
        self.assertEqual(P.plan(conflict, 3)["status"], "BLOCKED")

    def test_cycle(self):
        cyc = [
            {"id": "a", "agent": "dragon3-reviewer", "read_only": True, "depends_on": ["b"]},
            {"id": "b", "agent": "dragon3-security", "read_only": True, "depends_on": ["a"]},
        ]
        out = P.plan(cyc, 3)
        self.assertEqual(out["status"], "BLOCKED")
        self.assertTrue(any("cycle" in e for e in out["errors"]))


if __name__ == "__main__":
    unittest.main()
