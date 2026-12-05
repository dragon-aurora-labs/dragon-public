"""One-command DRAGON launcher installer (standard library only).

Usage:
  python install.py                 # install a per-user launcher
  python install.py --dry-run       # show the plan
  python install.py --uninstall     # remove the managed launcher
  python install.py --project DIR   # also write project adapters
"""
import argparse
import os
import pathlib
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parent
MARKER = "DRAGON managed launcher"


def launcher_paths(bin_dir):
    if os.name == "nt":
        return bin_dir / "dragon.cmd", bin_dir / "dragon.ps1"
    return bin_dir / "dragon", None


def write_launchers(bin_dir, dry_run):
    cmd, ps1 = launcher_paths(bin_dir)
    if cmd.exists():
        text = cmd.read_text(encoding="utf-8", errors="ignore")
        if MARKER not in text:
            raise SystemExit(f"refusing to overwrite non-DRAGON launcher: {cmd}")
    if dry_run:
        print(f"DRY_RUN: would write {cmd}" + (f" and {ps1}" if ps1 else ""))
        return
    bin_dir.mkdir(parents=True, exist_ok=True)
    if os.name == "nt":
        body = (f"@echo off\nrem {MARKER}\n"
                f'set "DRAGON_ROOT={ROOT}"\n'
                'set "PYTHONPATH=%DRAGON_ROOT%"\n'
                f'"{sys.executable}" -m dragon_cli %*\n')
        cmd.write_text(body, encoding="ascii")
        ps = (f"# {MARKER}\n"
              f"$env:DRAGON_ROOT = '{ROOT}'\n"
              f"$env:PYTHONPATH = '{ROOT}'\n"
              f"& '{sys.executable}' -m dragon_cli @args\n"
              "exit $LASTEXITCODE\n")
        ps1.write_text(ps, encoding="utf-8")
    else:
        body = (f"#!/usr/bin/env sh\n# {MARKER}\n"
                f"DRAGON_ROOT='{ROOT}'\n"
                "export DRAGON_ROOT\n"
                'PYTHONPATH="$DRAGON_ROOT${PYTHONPATH:+:$PYTHONPATH}"\n'
                "export PYTHONPATH\n"
                f"exec '{sys.executable}' -m dragon_cli \"$@\"\n")
        cmd.write_text(body, encoding="utf-8")
        cmd.chmod(0o755)
    print(f"installed {cmd}")


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--bin-dir", default=str(pathlib.Path.home() / ".dragon" / "bin"))
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--uninstall", action="store_true")
    ap.add_argument("--project")
    ap.add_argument("--platform", default="auto")
    args = ap.parse_args()
    if sys.version_info < (3, 10):
        raise SystemExit("Python 3.10+ is required")
    if not (ROOT / "V3" / "runtime" / "dragon_checkpoint.py").is_file():
        raise SystemExit(f"DRAGON package not found under {ROOT}")
    bin_dir = pathlib.Path(args.bin_dir).expanduser()
    cmd, ps1 = launcher_paths(bin_dir)
    if args.uninstall:
        for path in (cmd, ps1):
            if path and path.exists():
                if MARKER not in path.read_text(encoding="utf-8", errors="ignore"):
                    print(f"skip non-DRAGON launcher: {path}")
                    continue
                if args.dry_run:
                    print(f"DRY_RUN: would remove {path}")
                else:
                    path.unlink()
                    print(f"removed {path}")
        return 0
    write_launchers(bin_dir, args.dry_run)
    print(f"Add {bin_dir} to PATH or call {cmd} directly.")
    if args.project:
        project = pathlib.Path(args.project).resolve()
        command = [sys.executable, "-m", "dragon_cli", "install",
                   "--project", str(project), "--platform", args.platform, "--write"]
        if args.dry_run:
            print("DRY_RUN:", " ".join(command))
        else:
            env = os.environ.copy()
            env["PYTHONPATH"] = str(ROOT)
            return subprocess.run(command, cwd=str(ROOT), env=env).returncode
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
