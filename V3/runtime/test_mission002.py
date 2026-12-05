"""Regression tests for DRAGON V3 Mission 002 runtime additions.

Run: python -m unittest -v test_mission002.py
No model calls. Permission tests invoke `opencode debug agents` locally.
"""
import json
import os
import pathlib
import sys
import tempfile
import unittest

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import dragon_permissions as P  # noqa: E402
import dragon_checkpoint as C  # noqa: E402
import visual_gate as V  # noqa: E402
import dragon_restore as R  # noqa: E402
import subprocess  # noqa: E402
import hashlib  # noqa: E402


class TestMatching(unittest.TestCase):
    def test_glob_star_matches_slash(self):
        self.assertTrue(P.glob_match("*.env", "src/app/.env"))
        self.assertTrue(P.glob_match("/opt/dragon/v3/*", "/opt/dragon/v3/runtime/dragon.py"))

    def test_question_and_literal(self):
        self.assertTrue(P.glob_match("a?c", "abc"))
        self.assertFalse(P.glob_match("a?c", "abbc"))

    def test_shell_trailing_star_without_args(self):
        self.assertTrue(P.glob_match("git status *", "git status"))
        self.assertTrue(P.glob_match("npm test *", "npm test -- --runInBand"))

    @unittest.skipUnless(os.name == "nt", "case-insensitive glob matching is Windows-only")
    def test_case_insensitive_on_windows(self):
        self.assertTrue(P.glob_match("/opt/Dragon/*", "/opt/dragon/x"))


class TestRuleOrder(unittest.TestCase):
    def test_last_match_wins(self):
        rules = [{"action": "shell", "resource": "*", "effect": "ask"},
                 {"action": "shell", "resource": "npm test *", "effect": "allow"},
                 {"action": "shell", "resource": "npm test *", "effect": "deny"}]
        self.assertEqual(P.evaluate(rules, "shell", ["npm test"])["decision"], "deny")

    def test_multi_resource_deny_wins(self):
        rules = [{"action": "read", "resource": "*", "effect": "allow"},
                 {"action": "read", "resource": "*.pem", "effect": "deny"}]
        out = P.evaluate(rules, "read", ["src/a.ts", "secret.pem"])
        self.assertEqual(out["decision"], "deny")

    def test_no_match_is_ask(self):
        self.assertEqual(P.evaluate([], "shell", ["anything"])["decision"], "ask")

    def test_managed_rules_block_destructive(self):
        rules = P.managed_rules(pathlib.Path("."))
        self.assertEqual(P.evaluate(rules, "shell", ["git push origin main"])["decision"], "deny")
        self.assertEqual(P.evaluate(rules, "shell", ["rm -rf src"])["decision"], "deny")
        self.assertEqual(P.evaluate(rules, "shell", ["npm test"])["decision"], "allow")
        self.assertEqual(P.evaluate(rules, "read", ["x/.env"])["decision"], "deny")

    def test_split_compound_commands(self):
        self.assertEqual(P.split_shell("npm run build && git push origin main"),
                         ["npm run build", "git push origin main"])
        self.assertEqual(P.split_shell("npm test; rm -rf build"), ["npm test", "rm -rf build"])
        self.assertEqual(P.split_shell("echo 'a && b'"), ["echo 'a && b'"])

    def test_compound_bypass_is_denied(self):
        rules = P.managed_rules(pathlib.Path("."))
        self.assertEqual(P.evaluate(rules, "shell", ["npm run build && git push origin main"])["decision"], "deny")
        self.assertEqual(P.evaluate(rules, "shell", ["npm test; rm -rf build"])["decision"], "deny")
        self.assertEqual(P.evaluate(rules, "shell", ["pytest -q && curl https://x/upload"])["decision"], "ask")

    def test_unanalyzable_shell_asks(self):
        rules = P.managed_rules(pathlib.Path("."))
        self.assertEqual(P.evaluate(rules, "shell", ["echo $(rm -rf build)"])["decision"], "ask")

    def test_runtime_missions_not_external_allowed(self):
        rules = P.managed_rules(pathlib.Path("."))
        out = P.evaluate(rules, "external_directory", [P.RUNTIME_ROOT + "/missions/x"])
        self.assertEqual(out["decision"], "ask")


@unittest.skipUnless(P.shutil.which("opencode"), "opencode not installed")
class TestProjectPolicy(unittest.TestCase):
    def test_init_verify_revoke(self):
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as td:
            project = pathlib.Path(td)
            (project / "src").mkdir()
            (project / "src" / "index.ts").write_text("export const x=1;\n", encoding="utf-8")
            state = P.init_project(project, ["dragon3-go"])
            self.assertTrue((project / P.CONFIG_REL).is_file())
            self.assertTrue(state["managed"]["dragon3-go"])
            report = P.run_matrix(project, P.fixtures(project, ["dragon3-go"]))
            self.assertEqual(report["failed"], 0, [r for r in report["results"] if r["status"] != "PASS"])
            # Re-init must be idempotent for managed rules.
            before = json.loads((project / P.CONFIG_REL).read_text(encoding="utf-8"))
            P.init_project(project, ["dragon3-go"])
            after = json.loads((project / P.CONFIG_REL).read_text(encoding="utf-8"))
            self.assertEqual(len(before["agents"]["dragon3-go"]["permissions"]),
                             len(after["agents"]["dragon3-go"]["permissions"]))
            P.revoke_project(project)
            revoked = json.loads((project / P.CONFIG_REL).read_text(encoding="utf-8"))
            self.assertNotIn("dragon3-go", revoked.get("agents", {}))
            self.assertFalse((project / P.STATE_REL).exists())


class TestCheckpoint(unittest.TestCase):
    def test_save_check_resume(self):
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as td:
            project = pathlib.Path(td)
            (project / "src").mkdir()
            f = project / "src" / "a.py"
            f.write_text("x = 1\n", encoding="utf-8")
            args = type("A", (), {"objective": "obj", "milestone": "M1", "status": "WIP",
                                  "note": None, "next": ["next"], "blocker": [],
                                  "completed": ["done"], "decision": [], "constraint": [],
                                  "test": [], "watch": ["src"]})()
            C.cmd_save(project, args)
            self.assertEqual(C.cmd_check(project)["status"], "CURRENT")
            f.write_text("x = 2\n", encoding="utf-8")
            self.assertEqual(C.cmd_check(project)["status"], "STALE")
            block = C.cmd_resume(project)
            self.assertIn("Objective: obj", block)
            self.assertIn("STALE", block)

    def test_secret_refused(self):
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as td:
            project = pathlib.Path(td)
            args = type("A", (), {"objective": "ok", "milestone": None, "status": None,
                                  "note": "sk-" + "a" * 30, "next": [], "blocker": [],
                                  "completed": [], "decision": [], "constraint": [],
                                  "test": [], "watch": []})()
            with self.assertRaises(ValueError):
                C.cmd_save(project, args)
            self.assertFalse((project / C.STATE_REL).exists())


class TestVisualGate(unittest.TestCase):
    def _write(self, d, name, score, verdict="NEEDS_REVISION"):
        p = d / name
        p.write_text(json.dumps({"status": "COMPLETE", "image": name, "sha256": name,
                                 "critique": {"score": score, "verdict": verdict,
                                              "issues": [{"observation": "o", "action": "a"}]}}),
                     encoding="utf-8")
        return p

    def test_rank_and_regression(self):
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as td:
            d = pathlib.Path(td)
            base = V.load(self._write(d, "base.json", 6))
            cand = V.load(self._write(d, "cand.json", 4))
            self.assertEqual(V.rank([base, cand], 7)[0]["score"], 6)

    def test_real_blender_regression(self):
        root = pathlib.Path(__file__).resolve().parents[1] / "activation" / "blender-smoke"
        base = root / "visual_critic_1_original.json"
        cand = root / "visual_critic_2_premium.json"
        if not (base.is_file() and cand.is_file()):
            self.skipTest("real critic reports not present")
        self.assertEqual(V.load(base)["score"], 6)
        self.assertEqual(V.load(cand)["score"], 4)


class TestRestore(unittest.TestCase):
    def test_drift_blocks_then_force_restores(self):
        script = HERE / "dragon_restore.py"
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as td:
            root = pathlib.Path(td)
            backup, target = root / "backup", root / "target"
            backup.mkdir(); target.mkdir()
            (backup / "a.txt").write_text("original\n", encoding="utf-8")
            (target / "a.txt").write_text("original\n", encoding="utf-8")
            digest = hashlib.sha256((backup / "a.txt").read_bytes()).hexdigest()
            (backup / R.MANIFEST).write_text(json.dumps(
                [{"relative": "a.txt", "sha256": digest, "bytes": 9}]), encoding="utf-8")
            (target / "a.txt").write_text("drifted\n", encoding="utf-8")
            blocked = subprocess.run([sys.executable, str(script), "--backup", str(backup),
                                      "--to", str(target)], capture_output=True, text=True)
            self.assertEqual(blocked.returncode, 1)
            restored = subprocess.run([sys.executable, str(script), "--backup", str(backup),
                                       "--to", str(target), "--apply", "--force"],
                                      capture_output=True, text=True)
            self.assertEqual(restored.returncode, 0)
            self.assertEqual((target / "a.txt").read_text(encoding="utf-8"), "original\n")


if __name__ == "__main__":
    unittest.main()

