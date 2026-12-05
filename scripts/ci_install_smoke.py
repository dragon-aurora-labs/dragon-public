"""Install the built wheel in a fresh venv and run core CLI smoke checks."""
import os
import pathlib
import subprocess
import sys
import tempfile

WHEEL = pathlib.Path(sys.argv[1]).resolve()


def main():
    with tempfile.TemporaryDirectory() as td:
        base = pathlib.Path(td)
        venv = base / "venv"
        project = base / "project with spaces" / "проект"
        project.mkdir(parents=True)
        subprocess.run([sys.executable, "-m", "venv", str(venv)], check=True)
        py = venv / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
        dragon = venv / ("Scripts/dragon.exe" if os.name == "nt" else "bin/dragon")
        subprocess.run([str(py), "-m", "pip", "install", "--no-index", "--no-deps", str(WHEEL)],
                       check=True, capture_output=True)
        env = os.environ.copy()
        env["PYTHONUTF8"] = "1"
        for key in ("DRAGON_ROOT", "DRAGON_V3_ROOT", "PYTHONPATH"):
            env.pop(key, None)
        checks = [
            [str(dragon), "--version"],
            [str(dragon), "doctor", "--project", str(project), "--json"],
            [str(dragon), "init", "--project", str(project)],
            [str(dragon), "verify", "--project", str(project), "--json"],
            [str(dragon), "install", "--project", str(project), "--platform", "codex", "--write"],
            [str(dragon), "uninstall", "--project", str(project), "--write"],
        ]
        for cmd in checks:
            p = subprocess.run(cmd, cwd=str(project), env=env, capture_output=True,
                               text=True, encoding="utf-8", errors="replace", timeout=120)
            if p.returncode != 0:
                raise SystemExit(f"smoke failed ({p.returncode}): {' '.join(cmd)}\n{p.stdout}\n{p.stderr}")
        print(f"PASS installed wheel smoke ({len(checks)} checks)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
