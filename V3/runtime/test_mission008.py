"""Regression tests for MISSION 008 universal adapters and state locking.

Run: python -m unittest -v test_mission008.py
No model calls, no external services.
"""
import json
import pathlib
import subprocess
import sys
import tempfile
import tomllib
import unittest

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "universal"))

import dragon_checkpoint as C  # noqa: E402
import install_adapter as A  # noqa: E402


def args(**kw):
    base = dict(objective=None, milestone=None, status=None, note=None, next=[],
                blocker=[], completed=[], decision=[], constraint=[], test=[], watch=[])
    base.update(kw)
    return type("A", (), base)()


class TestAdapters(unittest.TestCase):
    def test_merge_is_idempotent_and_preserves(self):
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as td:
            project = pathlib.Path(td)
            (project / "AGENTS.md").write_text("# Existing project\nkeep me\n", encoding="utf-8")
            (project / ".codex").mkdir()
            (project / ".codex" / "config.toml").write_text('[mcp_servers.existing]\ncommand = "x"\n', encoding="utf-8")
            acts = A.install(project, ["opencode", "codex", "antigravity", "cursor", "claude", "gemini"], True)
            self.assertTrue(acts)
            text = (project / "AGENTS.md").read_text(encoding="utf-8")
            self.assertEqual(text.count(A.START), 1)
            self.assertEqual(text.count(A.END), 1)
            self.assertIn("keep me", text)
            cfg = tomllib.loads((project / ".codex/config.toml").read_text(encoding="utf-8"))
            self.assertIn("existing", cfg["mcp_servers"])
            self.assertIn("dragon-playwright", cfg["mcp_servers"])
            for rel in (".mcp.json", ".cursor/mcp.json", ".gemini/settings.json"):
                data = json.loads((project / rel).read_text(encoding="utf-8"))
                self.assertIn("dragon-context7", data["mcpServers"])
            self.assertTrue((project / ".agents/skills/dragon3-universal/SKILL.md").is_file())
            self.assertTrue((project / ".cursor/rules/dragon.mdc").is_file())
            # Re-run must not duplicate the managed block or MCP entries.
            A.install(project, ["codex", "antigravity"], True)
            text2 = (project / "AGENTS.md").read_text(encoding="utf-8")
            self.assertEqual(text2.count(A.START), 1)
            self.assertEqual((project / ".codex/config.toml").read_text(encoding="utf-8").count("[mcp_servers.dragon-playwright]"), 1)


class TestSharedStateLock(unittest.TestCase):
    def test_concurrent_saves_are_serialized(self):
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as td:
            project = pathlib.Path(td)
            cmd = [sys.executable, str(HERE / "dragon_checkpoint.py"), "save", "--project", str(project)]
            p1 = subprocess.Popen(cmd + ["--milestone", "one", "--status", "IN_PROGRESS"],
                                  stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            p2 = subprocess.Popen(cmd + ["--milestone", "two", "--status", "IN_PROGRESS"],
                                  stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            self.assertEqual(p1.wait(timeout=20), 0)
            self.assertEqual(p2.wait(timeout=20), 0)
            data = C.load(project)
            self.assertEqual(data["revision"], 2)
            self.assertEqual(len(data.get("history", [])), 2)
            self.assertTrue((project / "docs/dragon/checkpoint.lock").is_file())
            # Atomic JSON remains parseable.
            json.loads((project / "docs/dragon/checkpoint.json").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
