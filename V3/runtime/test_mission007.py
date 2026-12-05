"""Regression tests for MISSION 007 additions.

Run: python -m unittest -v test_mission007.py
No network or model calls.
"""
import json
import pathlib
import sys
import tempfile
import unittest

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import dragon_ops as O  # noqa: E402
import dragon_capabilities as C  # noqa: E402

BLENDER_MCP = HERE.parent / "frameworks" / "blender-mcp-2.5.0" / ".venv" / "Scripts" / "python.exe"


class TestOpsOutbox(unittest.TestCase):
    def test_emit_plane_and_n8n(self):
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as td:
            project = pathlib.Path(td)
            (project / "docs" / "dragon").mkdir(parents=True)
            (project / "docs" / "dragon" / "checkpoint.json").write_text(json.dumps({
                "revision": 3, "objective": "ship health endpoint", "milestone": "M2 green",
                "status": "DONE", "completed": ["route"], "tests": ["npm test|PASS|3"],
                "next_actions": [],
            }), encoding="utf-8")
            data = O.load(project)
            payloads = O.build(project, data)
            self.assertIn("[DRAGON]", payloads["plane_issue"]["title"])
            self.assertEqual(payloads["n8n_event"]["event"], "dragon.milestone")
            self.assertEqual(payloads["n8n_event"]["checkpoint"]["revision"], 3)
            self.assertNotIn("password", json.dumps(payloads).lower())

    @unittest.skipUnless(BLENDER_MCP.is_file(), "Blender MCP 2.5 fixture not installed")
    def test_blender_route_is_2_5(self):
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as td:
            project = pathlib.Path(td)
            out = C.scaffold_mcp("blender", project, False)
            self.assertEqual(out["version"], "2.5.0")
            self.assertIn("blender-mcp-2.5.0", out["entry"]["command"][0])
            self.assertEqual(out["entry"]["environment"]["BLENDER_MCP_SAFE_MODE"], "1")


if __name__ == "__main__":
    unittest.main()
