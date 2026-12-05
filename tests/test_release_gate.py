"""MISSION-010 release-gate tests: payload completeness, reproducibility, safety."""
import json
import os
import pathlib
import subprocess
import sys
import tempfile
import unittest
import zipfile

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "V3" / "runtime"))
sys.path.insert(0, str(ROOT / "V3" / "universal"))
os.environ.setdefault("DRAGON_ROOT", str(ROOT))

import dragon_cli.cli as cli  # noqa: E402
import install_adapter as A  # noqa: E402


class TestPayload(unittest.TestCase):
    def build(self, out):
        p = subprocess.run([sys.executable, str(ROOT / "scripts/build_wheel.py"), "--out", out],
                           capture_output=True, text=True)
        self.assertEqual(p.returncode, 0, p.stderr)
        return list(pathlib.Path(out).glob("*.whl"))[0]

    def test_payload_completeness(self):
        with tempfile.TemporaryDirectory() as td:
            wheel = self.build(td)
            with zipfile.ZipFile(wheel) as zf:
                names = zf.namelist()
            agents = [n for n in names if n.startswith("dragon_cli/_payload/V3/global/agents/")
                      and n.endswith(".md")]
            skills = [n for n in names if n.endswith("/SKILL.md")]
            self.assertEqual(len(agents), 22)
            self.assertEqual(len(skills), 50)
            self.assertIn("dragon_cli/_payload/V3/universal/install_adapter.py", names)
            self.assertIn("dragon_cli/_payload/V3/runtime/dragon_checkpoint.py", names)

    def test_reproducible_build(self):
        with tempfile.TemporaryDirectory() as a, tempfile.TemporaryDirectory() as b:
            h1 = self.build(a).read_bytes()
            h2 = self.build(b).read_bytes()
            self.assertEqual(h1, h2, "wheel build is not byte-identical")

    def test_symlink_targets_blocked(self):
        with tempfile.TemporaryDirectory() as td:
            project = pathlib.Path(td)
            outside = project.parent / (project.name + "-outside.md")
            outside.write_text("outside\n", encoding="utf-8")
            try:
                os.symlink(outside, project / "AGENTS.md")
                actions = A.install(project, ["codex"], False)
            except (OSError, NotImplementedError):
                if os.name != "nt":
                    self.skipTest("symlink creation unavailable")
                outside_dir = project.parent / (project.name + "-outside-dir")
                outside_dir.mkdir()
                junction = project / ".agents"
                made = subprocess.run(["cmd", "/c", "mklink", "/J", str(junction), str(outside_dir)],
                                      capture_output=True).returncode == 0
                if not made:
                    self.skipTest("junction creation unavailable")
                try:
                    actions = A.install(project, ["antigravity"], False)
                finally:
                    os.rmdir(junction)
                    outside_dir.rmdir()
            blocked = [x for x in actions if x.get("action") == "BLOCKED"]
            self.assertTrue(blocked, actions)

    def test_command_surface(self):
        parser = cli.build_parser()
        actions = [a for a in parser._actions if a.dest == "command"][0]
        self.assertEqual(len(actions.choices), 16)
        for name in ("install", "setup", "doctor", "init", "status", "resume", "route",
                     "verify", "checkpoint", "tool", "platforms", "capabilities",
                     "config", "backup", "update", "uninstall"):
            self.assertIn(name, actions.choices)


if __name__ == "__main__":
    unittest.main()
