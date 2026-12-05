"""MISSION-009 packaging, portability and CLI tests (standard library only)."""
import contextlib
import io
import json
import os
import pathlib
import re
import subprocess
import sys
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "V3" / "runtime"))
sys.path.insert(0, str(ROOT / "V3" / "universal"))
os.environ.setdefault("DRAGON_ROOT", str(ROOT))

import dragon_cli.cli as cli  # noqa: E402
import install_adapter as A  # noqa: E402


def run(*argv):
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        rc = cli.main(list(argv))
    return rc, buf.getvalue()


class TestCli(unittest.TestCase):
    def test_version_and_commands(self):
        self.assertTrue(cli.__version__)
        parser = cli.build_parser()
        actions = [a for a in parser._actions if a.dest == "command"][0]
        names = set(actions.choices)
        expected = {"install", "setup", "doctor", "init", "status", "resume", "route",
                    "verify", "update", "uninstall", "platforms", "capabilities", "config",
                    "backup", "checkpoint", "tool"}
        self.assertTrue(expected.issubset(names), expected - names)

    def test_platform_detection(self):
        rows = cli.detect_platforms(None)
        self.assertEqual([r["platform"] for r in rows], cli.PLATFORM_IDS)

    def test_init_status_resume_verify(self):
        with tempfile.TemporaryDirectory() as td:
            project = pathlib.Path(td)
            rc, _ = run("init", "--project", td, "--objective", "cli test")
            self.assertEqual(rc, 0)
            self.assertTrue((project / "docs/dragon/checkpoint.json").is_file())
            rc, out = run("status", "--project", td, "--json")
            self.assertEqual(rc, 0)
            self.assertEqual(json.loads(out)["objective"], "cli test")
            rc, out = run("resume", "--project", td)
            self.assertEqual(rc, 0)
            self.assertIn("cli test", out)
            rc, out = run("verify", "--project", td, "--json")
            self.assertEqual(rc, 0)
            self.assertEqual(json.loads(out)["status"], "PASS")

    def test_install_and_uninstall_managed_block(self):
        with tempfile.TemporaryDirectory() as td:
            project = pathlib.Path(td)
            (project / "AGENTS.md").write_text("# Existing project\n", encoding="utf-8")
            rc, _ = run("install", "--project", td, "--platform", "codex", "--write")
            self.assertEqual(rc, 0)
            text = (project / "AGENTS.md").read_text(encoding="utf-8")
            self.assertEqual(text.count(A.START), 1)
            self.assertIn("# Existing project", text)
            rc, _ = run("uninstall", "--project", td, "--write")
            self.assertEqual(rc, 0)
            text = (project / "AGENTS.md").read_text(encoding="utf-8")
            self.assertNotIn(A.START, text)
            self.assertIn("# Existing project", text)

    def test_no_personal_paths_in_shipped_source(self):
        pattern = re.compile("F:" + r"[\\/]Tools|C:" + r"[\\/](?:Tools|Users)[\\/][^\\/]+|/mnt/f/")
        offenders = []
        for base in ("runtime", "universal", "global", "addons"):
            for path in (ROOT / "V3" / base).rglob("*"):
                if path.is_file() and path.suffix.lower() in (".py", ".md", ".json", ".ps1"):
                    text = path.read_text(encoding="utf-8", errors="ignore")
                    if pattern.search(text):
                        offenders.append(path.relative_to(ROOT).as_posix())
        self.assertEqual(offenders, [])

    def test_wheel_build(self):
        with tempfile.TemporaryDirectory() as td:
            p = subprocess.run([sys.executable, str(ROOT / "scripts/build_wheel.py"),
                                "--out", td], capture_output=True, text=True)
            self.assertEqual(p.returncode, 0, p.stderr)
            wheels = list(pathlib.Path(td).glob("*.whl"))
            self.assertEqual(len(wheels), 1)
            self.assertTrue(wheels[0].with_name(wheels[0].name + ".sha256").is_file())


if __name__ == "__main__":
    unittest.main()
