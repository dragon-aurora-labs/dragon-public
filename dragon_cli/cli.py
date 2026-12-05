"""Portable DRAGON command line interface.

Reuses the existing V3 runtime (checkpoint, router, adapters, capabilities).
Standard library only; no cloud calls, no credential access.
"""
import argparse
import datetime
import json
import os
import pathlib
import shutil
import subprocess
import sys
import zipfile

from . import __version__


def _bundle_root():
    candidate = pathlib.Path(__file__).resolve().parent / "_payload"
    if (candidate / "V3" / "runtime" / "dragon_checkpoint.py").is_file():
        return candidate
    return None


def _find_root():
    env = os.environ.get("DRAGON_ROOT")
    if env and (pathlib.Path(env) / "V3" / "runtime" / "dragon_checkpoint.py").is_file():
        return pathlib.Path(env).expanduser().resolve()
    bundle = _bundle_root()
    if bundle:
        return bundle
    starts = [pathlib.Path.cwd().resolve(), pathlib.Path(__file__).resolve().parent]
    for start in starts:
        for candidate in (start, *start.parents):
            if (candidate / "V3" / "runtime" / "dragon_checkpoint.py").is_file():
                return candidate
    return None


ROOT = _find_root()
if ROOT is None:
    print("DRAGON installation not found. Set DRAGON_ROOT to the repository root.", file=sys.stderr)
    raise SystemExit(2)
V3 = ROOT / "V3"
RUNTIME = V3 / "runtime"
UNIVERSAL = V3 / "universal"
sys.path.insert(0, str(RUNTIME))
sys.path.insert(0, str(UNIVERSAL))
os.environ.setdefault("DRAGON_ROOT", str(ROOT))

import dragon_checkpoint as C  # noqa: E402
import dragon_paths  # noqa: E402
import dragon_router as R  # noqa: E402
import dragon_universal as U  # noqa: E402
import install_adapter as A  # noqa: E402

PLATFORM_IDS = ["opencode", "codex", "antigravity", "cursor", "claude", "gemini"]
HOME = pathlib.Path.home()
LOCALAPPDATA = pathlib.Path(os.environ.get("LOCALAPPDATA", HOME / "AppData" / "Local"))


def _out(data, as_json=False):
    if as_json:
        print(json.dumps(data, indent=2, default=str))
    else:
        print(data if isinstance(data, str) else json.dumps(data, indent=2, default=str))


def _run_version(cmd, timeout=8):
    try:
        exe = shutil.which(cmd[0]) if cmd else None
        if os.name == "nt" and exe and pathlib.Path(exe).suffix.lower() in (".cmd", ".bat"):
            cmd = [os.environ.get("COMSPEC", "cmd.exe"), "/c", *cmd]
        p = subprocess.run(cmd, capture_output=True, text=True, errors="replace", timeout=timeout)
        if p.returncode == 0:
            return (p.stdout or p.stderr).strip().splitlines()[0][:90]
    except (OSError, subprocess.SubprocessError, IndexError):
        pass
    return None


def _first_existing(*paths):
    for p in paths:
        if p and pathlib.Path(p).exists():
            return pathlib.Path(p)
    return None


def detect_platforms(project):
    rows = []
    specs = {
        "opencode": (["opencode", "--version"], HOME / ".config" / "opencode"),
        "codex": (["codex", "--version"], HOME / ".codex"),
        "antigravity": (["antigravity", "--version"], HOME / ".gemini" / "config" / "mcp_config.json"),
        "cursor": (["cursor", "--version"], HOME / ".cursor"),
        "claude": (["claude", "--version"], HOME / ".claude"),
        "gemini": (["gemini", "--version"], HOME / ".gemini"),
    }
    for pid in PLATFORM_IDS:
        cmd, config = specs[pid]
        exe = shutil.which(cmd[0])
        version = _run_version(cmd) if exe else None
        extra = None
        if pid == "antigravity" and not exe:
            extra = _first_existing(LOCALAPPDATA / "Programs" / "Antigravity IDE")
            if extra:
                version = version or "installed (no CLI)"
        rows.append({
            "platform": pid,
            "installed": bool(exe or extra),
            "executable": exe or (str(extra) if extra else None),
            "version": version,
            "config": str(config),
            "project_integration": _integration(project, pid),
        })
    return rows


def _integration(project, pid):
    if not project:
        return False
    agents = project / "AGENTS.md"
    if agents.is_file() and A.START in agents.read_text(encoding="utf-8", errors="ignore"):
        return True
    files = {
        "opencode": [".opencode/skills/dragon3-universal/SKILL.md"],
        "codex": [".codex/config.toml", ".agents/skills/dragon3-universal/SKILL.md"],
        "antigravity": [".agents/skills.json"],
        "cursor": [".cursor/rules/dragon.mdc"],
        "claude": ["CLAUDE.md"],
        "gemini": ["GEMINI.md"],
    }
    return any((project / rel).is_file() for rel in files.get(pid, []))


def cmd_platforms(args):
    project = pathlib.Path(args.project).resolve() if args.project else None
    rows = detect_platforms(project)
    if args.json:
        _out({"platforms": rows}, True)
    else:
        print(f"{'platform':<12} {'installed':<10} {'version':<24} integration")
        for row in rows:
            print(f"{row['platform']:<12} {str(row['installed']):<10} "
                  f"{str(row['version'] or '-'):<24} {row['project_integration']}")
    return 0


def _selected_platforms(value):
    if not value or value == "auto":
        return [row["platform"] for row in detect_platforms(None) if row["installed"]]
    return [p.strip() for p in value.split(",") if p.strip()]


def cmd_install(args):
    project = pathlib.Path(args.project).resolve()
    platforms = _selected_platforms(args.platform)
    if not platforms:
        _out({"status": "BLOCKED", "reason": "no installed platform detected; pass --platform"},
             args.json)
        return 2
    actions = A.install(project, platforms, args.write)
    result = {"status": "WRITTEN" if args.write else "DRY_RUN", "project": str(project),
              "platforms": platforms, "actions": actions}
    _out(result if args.json else
         f"{result['status']}: {len(actions)} actions for {', '.join(platforms)}", args.json)
    return 0


def cmd_setup(args):
    rc = cmd_install(args)
    if rc == 0 and not args.json:
        print("\nNext: dragon doctor\n      dragon init\n      dragon resume")
    return rc


def _tool_status():
    checks = {
        "playwright_mcp": V3 / "tools/npm/node_modules/@playwright/mcp/cli.js",
        "chrome_devtools": V3 / "tools/npm/node_modules/chrome-devtools-mcp/out/Default/gen/src/bin/chrome-devtools-mcp.js",
        "serena": V3 / "frameworks/serena/.venv/Scripts/serena.exe",
        "grasp": dragon_paths.grasp_mcp_cli(),
        "gitleaks": V3 / "tools/security/gitleaks-v8.30.1/gitleaks.exe",
        "trivy": V3 / "tools/security/trivy-v0.76.2/trivy.exe",
        "promptfoo": V3 / "tools/npm/node_modules/promptfoo/dist/src/entrypoint.js",
        "openspec": V3 / "tools/npm/node_modules/@fission-ai/openspec/bin/openspec.js",
        "blender": V3 / "tools/blender/blender-4.5.17-windows-x64/blender.exe",
        "gltf": V3 / "tools/npm/node_modules/@gltf-transform/cli/bin/cli.js",
        "repowiki": shutil.which("repowiki"),
        "semgrep": shutil.which("semgrep"),
        "ollama": shutil.which("ollama"),
        "node": shutil.which("node"),
        "git": shutil.which("git"),
    }
    return {name: {"present": bool(path) and pathlib.Path(path).exists(),
                   "path": str(path) if path else None} for name, path in checks.items()}


def cmd_doctor(args):
    problems, warnings = [], []
    checks = []
    py_ok = sys.version_info >= (3, 10)
    checks.append({"check": "python>=3.10", "status": "PASS" if py_ok else "FAIL",
                   "detail": sys.version.split()[0]})
    if not py_ok:
        problems.append("Python 3.10+ required")
    for rel in ("V3/runtime/dragon_checkpoint.py", "V3/runtime/dragon_router.py",
                "V3/universal/dragon_universal.py", "V3/universal/install_adapter.py"):
        ok = (ROOT / rel).is_file()
        checks.append({"check": rel, "status": "PASS" if ok else "FAIL"})
        if not ok:
            problems.append(f"missing {rel}")
    checks.append({"check": "DRAGON_ROOT", "status": "PASS", "detail": str(ROOT)})
    for name, path in _tool_status().items():
        if path["present"]:
            checks.append({"check": f"optional:{name}", "status": "PASS", "detail": path["path"]})
        else:
            warnings.append(f"optional tool not installed: {name}")
    platforms = detect_platforms(pathlib.Path(args.project).resolve() if args.project else None)
    for row in platforms:
        checks.append({"check": f"platform:{row['platform']}",
                       "status": "PASS" if row["installed"] else "WARN",
                       "detail": row["version"] or "not installed"})
        if not row["installed"]:
            warnings.append(f"platform not installed: {row['platform']}")
    result = {"status": "FAIL" if problems else ("WARN" if warnings else "PASS"),
              "root": str(ROOT), "version": __version__, "checks": checks,
              "problems": problems, "warnings": warnings}
    if args.json:
        _out(result, True)
    else:
        print(f"DRAGON doctor: {result['status']} (root {ROOT})")
        for item in checks:
            if item["status"] != "PASS":
                print(f"  {item['status']:<5} {item['check']} {item.get('detail', '')}")
        for problem in problems:
            print(f"  FAIL  {problem}")
    return 0 if not problems else 2


def cmd_init(args):
    project = pathlib.Path(args.project).resolve()
    state = project / C.STATE_REL
    if state.is_file() and not args.force:
        _out({"status": "EXISTS", "checkpoint": str(state)}, args.json)
        return 0
    cmd = [sys.executable, str(RUNTIME / "dragon_checkpoint.py"), "save",
           "--project", str(project), "--objective", args.objective,
           "--milestone", args.milestone, "--status", "IN_PROGRESS",
           "--next", "Run dragon route --task <type> before implementation"]
    if args.dry_run:
        _out({"status": "DRY_RUN", "command": cmd}, args.json)
        return 0
    rc = subprocess.run(cmd, shell=False).returncode
    _out({"status": "WRITTEN" if rc == 0 else "FAILED", "checkpoint": str(state),
          "exit": rc}, args.json)
    return rc


def cmd_status(args):
    project = pathlib.Path(args.project).resolve()
    _out(U.status(project), args.json)
    return 0


def cmd_resume(args):
    print(C.cmd_resume(pathlib.Path(args.project).resolve()))
    return 0


def cmd_route(args):
    project = pathlib.Path(args.project).resolve()
    out = R.recommend(args.task, project, R.available())
    _out(out, args.json)
    return 0 if out.get("status") != "UNKNOWN_TASK" else 2


def cmd_verify(args):
    project = pathlib.Path(args.project).resolve()
    state = project / C.STATE_REL
    if not state.is_file():
        _out({"status": "BLOCKED", "reason": "NO_CHECKPOINT", "checkpoint": str(state)}, args.json)
        return 2
    data = C.load(project)
    missing = [k for k in U.REQUIRED if k not in data]
    schema_ok = data.get("schema") == "dragon3-checkpoint/1"
    drift = C.cmd_check(project)
    out = {"status": "PASS" if not missing and schema_ok else "BLOCKED",
           "schema": data.get("schema"), "missing_fields": missing, "drift": drift}
    _out(out, args.json)
    return 0 if out["status"] == "PASS" else 1


def cmd_checkpoint(args):
    cmd = [sys.executable, str(RUNTIME / "dragon_checkpoint.py"), *args.checkpoint_args]
    return subprocess.run(cmd, shell=False).returncode


def cmd_tool(args):
    name = pathlib.Path(args.script).name
    script = (RUNTIME / name).resolve()
    if script.parent != RUNTIME.resolve() or script.suffix != ".py" or not script.is_file():
        _out({"status": "BLOCKED", "reason": "runtime script must be a .py file inside V3/runtime",
              "script": name}, args.json)
        return 2
    return subprocess.run([sys.executable, str(script), *args.tool_args], shell=False).returncode


def cmd_capabilities(args):
    tools = _tool_status()
    packs = {
        "core": ["git", "node"],
        "repository-intelligence": ["serena", "grasp", "repowiki"],
        "browser-automation": ["playwright_mcp", "chrome_devtools"],
        "security": ["gitleaks", "trivy", "semgrep"],
        "ai-evaluation": ["promptfoo", "ollama"],
        "creative-3d": ["blender", "gltf"],
        "project-operations": ["openspec"],
    }
    out = {pack: {name: tools.get(name, {"present": False}) for name in names}
           for pack, names in packs.items()}
    if args.json:
        _out({"packs": out}, True)
    else:
        for pack, names in out.items():
            present = [n for n, v in names.items() if v["present"]]
            print(f"{pack:<26} {len(present)}/{len(names)}  {', '.join(present) or '-'}")
    return 0


def cmd_config(args):
    out = {"version": __version__, "root": str(ROOT), "v3": str(V3),
           "python": sys.executable, "dragon_python": dragon_paths.python_executable(),
           "env": {k: os.environ.get(k) for k in ("DRAGON_ROOT", "DRAGON_V3_ROOT",
                                                  "DRAGON_PYTHON", "OPENCODE_CONFIG_DIR")},
           "platforms": [row["platform"] for row in detect_platforms(None) if row["installed"]]}
    _out(out, args.json if hasattr(args, "json") else False)
    return 0


def _backup_file(project, path, backup_root):
    if _is_unsafe(project, path):
        raise ValueError("refusing to back up a symlinked or escaping path")
    rel = path.relative_to(project)
    target = backup_root / rel
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(path, target)


def _remove_block(text, start, end):
    while start in text:
        i = text.index(start)
        j = text.find(end, i)
        if j == -1:
            break
        j += len(end)
        text = (text[:i] + text[j:]).strip() + "\n"
    return text


def _is_unsafe(project, path):
    """Refuse to follow symlinks/junctions that escape the project tree."""
    try:
        resolved = path.resolve()
        resolved.relative_to(project.resolve())
    except (ValueError, OSError):
        return True
    current = project
    try:
        parts = path.relative_to(project).parts
    except ValueError:
        return True
    for part in parts:
        current = current / part
        if current.is_symlink() or getattr(current, "is_junction", lambda: False)():
            return True
    return False


def cmd_uninstall(args):
    project = pathlib.Path(args.project).resolve()
    stamp = datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    backup_root = project / "docs" / "dragon" / f"uninstall-backup-{stamp}"
    actions = []

    def record(path, action):
        actions.append({"path": path.relative_to(project).as_posix(), "action": action})

    def handle_text(rel, marker):
        path = project / rel
        if not path.is_file():
            return
        if _is_unsafe(project, path):
            record(path, "SKIP_UNSAFE")
            return
        text = path.read_text(encoding="utf-8", errors="ignore")
        if marker not in text:
            return
        new = _remove_block(text, A.START, A.END)
        record(path, "remove-managed-block")
        if args.write:
            _backup_file(project, path, backup_root)
            if new.strip():
                path.write_text(new, encoding="utf-8")
            else:
                path.unlink()

    def handle_skill_dir(rel):
        path = project / rel
        if path.is_dir() and (path / "SKILL.md").is_file():
            if _is_unsafe(project, path):
                record(path, "SKIP_UNSAFE")
                return
            if "dragon3-universal" in (path / "SKILL.md").read_text(encoding="utf-8", errors="ignore"):
                record(path, "remove-directory")
                if args.write:
                    _backup_file(project, path / "SKILL.md", backup_root)
                    shutil.rmtree(path)

    def handle_json(rel):
        path = project / rel
        if not path.is_file():
            return
        if _is_unsafe(project, path):
            record(path, "SKIP_UNSAFE")
            return
        try:
            data = json.loads(path.read_text(encoding="utf-8-sig"))
        except ValueError:
            return
        removed = []
        for key in ("mcpServers", "servers"):
            block = data.get(key)
            if isinstance(block, dict):
                for name in list(block):
                    if name.startswith("dragon-"):
                        block.pop(name)
                        removed.append(name)
        if removed:
            record(path, "remove-mcp:" + ",".join(removed))
            if args.write:
                _backup_file(project, path, backup_root)
                path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")

    def handle_codex_toml():
        path = project / ".codex" / "config.toml"
        if not path.is_file():
            return
        if _is_unsafe(project, path):
            record(path, "SKIP_UNSAFE")
            return
        text = path.read_text(encoding="utf-8", errors="ignore")
        lines = text.splitlines()
        kept, skip, removed = [], False, []
        for line in lines:
            stripped = line.strip()
            if stripped.startswith("[") and stripped.endswith("]"):
                skip = stripped.startswith("[mcp_servers.dragon-")
                if skip:
                    removed.append(stripped)
            if not skip:
                kept.append(line)
        if removed:
            record(path, "remove-mcp:" + ",".join(removed))
            if args.write:
                _backup_file(project, path, backup_root)
                new = "\n".join(kept).strip()
                if new:
                    path.write_text(new + "\n", encoding="utf-8")
                else:
                    path.unlink()

    handle_text("AGENTS.md", A.START)
    handle_text("CLAUDE.md", A.START)
    handle_text("GEMINI.md", A.START)
    for rel in (".opencode/skills/dragon3-universal", ".agents/skills/dragon3-universal",
                ".claude/skills/dragon3-universal", ".gemini/skills/dragon3-universal"):
        handle_skill_dir(rel)
    for rel in (".mcp.json", ".cursor/mcp.json", ".gemini/settings.json"):
        handle_json(rel)
    handle_codex_toml()
    cursor_rule = project / ".cursor" / "rules" / "dragon.mdc"
    if cursor_rule.is_file() and not _is_unsafe(project, cursor_rule) and "DRAGON universal core" in cursor_rule.read_text(encoding="utf-8", errors="ignore"):
        record(cursor_rule, "remove-file")
        if args.write:
            _backup_file(project, cursor_rule, backup_root)
            cursor_rule.unlink()
    agents_manifest = project / ".agents" / "skills.json"
    if agents_manifest.is_file() and not _is_unsafe(project, agents_manifest):
        try:
            data = json.loads(agents_manifest.read_text(encoding="utf-8-sig"))
            entries = data.get("entries") if isinstance(data, dict) else None
            if isinstance(entries, list):
                kept = [e for e in entries if e.get("path") != ".agents/skills"]
                if len(kept) != len(entries):
                    record(agents_manifest, "remove-skill-entry")
                    if args.write:
                        _backup_file(project, agents_manifest, backup_root)
                        if kept:
                            data["entries"] = kept
                            agents_manifest.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
                        else:
                            agents_manifest.unlink()
        except ValueError:
            pass
    for path in (project / ".codex" / "agents").glob("dragon-*.toml"):
        if _is_unsafe(project, path):
            record(path, "SKIP_UNSAFE")
            continue
        if "# DRAGON managed" in path.read_text(encoding="utf-8", errors="ignore"):
            record(path, "remove-file")
            if args.write:
                _backup_file(project, path, backup_root)
                path.unlink()
    result = {"status": "REMOVED" if args.write else "DRY_RUN", "project": str(project),
              "actions": actions, "backup": str(backup_root) if args.write and actions else None}
    _out(result if args.json else
         f"{result['status']}: {len(actions)} managed artifacts", args.json)
    return 0


def cmd_update(args):
    commit = _run_version(["git", "-C", str(ROOT), "rev-parse", "--short", "HEAD"])
    out = {"version": __version__, "root": str(ROOT), "commit": commit,
           "mode": "source checkout", "automatic_update": False,
           "instruction": "Update with 'git pull --ff-only' in the DRAGON checkout, then "
                          "re-run 'dragon doctor'. No files were changed."}
    _out(out, args.json)
    return 0


def cmd_backup(args):
    project = pathlib.Path(args.project).resolve()
    source = project / "docs" / "dragon"
    if not source.is_dir():
        _out({"status": "BLOCKED", "reason": "no docs/dragon state", "path": str(source)}, args.json)
        return 2
    stamp = datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    target_dir = project / "docs" / "dragon-backups"
    target_dir.mkdir(parents=True, exist_ok=True)
    base = target_dir / f"dragon-{stamp}"
    if args.dry_run:
        _out({"status": "DRY_RUN", "archive": str(base) + ".zip"}, args.json)
        return 0
    archive = pathlib.Path(shutil.make_archive(str(base), "zip", root_dir=str(source)))
    _out({"status": "WRITTEN", "archive": str(archive),
          "bytes": archive.stat().st_size}, args.json)
    return 0


def build_parser():
    ap = argparse.ArgumentParser(
        prog="dragon", description="DRAGON universal engineering CLI (local, standard library only).")
    ap.add_argument("--version", action="version", version=f"dragon {__version__}")
    ap.add_argument("--json", action="store_true", dest="json_top", help="machine-readable output")
    sub = ap.add_subparsers(dest="command", required=True)

    def add(name, func, help_text):
        p = sub.add_parser(name, help=help_text)
        p.add_argument("--json", action="store_true")
        p.add_argument("--project", default=".")
        p.set_defaults(func=func)
        return p

    p = add("install", cmd_install, "install project adapters (dry-run unless --write)")
    p.add_argument("--platform", default="auto", help="comma list or auto")
    p.add_argument("--write", action="store_true")
    p = add("setup", cmd_setup, "detect agents and prepare adapters")
    p.add_argument("--platform", default="auto")
    p.add_argument("--write", action="store_true")
    p = add("doctor", cmd_doctor, "check installation, platforms and optional tools")
    p = add("init", cmd_init, "initialize a project checkpoint")
    p.add_argument("--objective", default="DRAGON project initialized")
    p.add_argument("--milestone", default="Project initialized")
    p.add_argument("--force", action="store_true")
    p.add_argument("--dry-run", action="store_true")
    add("status", cmd_status, "show checkpoint status and drift")
    add("resume", cmd_resume, "print the bounded resume block")
    p = add("route", cmd_route, "recommend a minimal task profile")
    p.add_argument("--task", required=True)
    add("verify", cmd_verify, "validate checkpoint schema and drift")
    p = add("checkpoint", cmd_checkpoint, "pass through to dragon_checkpoint.py")
    p.add_argument("checkpoint_args", nargs=argparse.REMAINDER)
    p = add("tool", cmd_tool, "run an allowlisted V3/runtime script")
    p.add_argument("script")
    p.add_argument("tool_args", nargs=argparse.REMAINDER)
    p = add("platforms", cmd_platforms, "detect coding agents and integration")
    p = add("capabilities", cmd_capabilities, "show optional capability packs")
    p = add("config", cmd_config, "show resolved configuration")
    p = add("backup", cmd_backup, "archive project checkpoint state")
    p.add_argument("--dry-run", action="store_true")
    p = add("update", cmd_update, "show manual update instructions")
    p = add("uninstall", cmd_uninstall, "remove managed project adapters (dry-run unless --write)")
    p.add_argument("--write", action="store_true")
    return ap


def main(argv=None):
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    parser = build_parser()
    args = parser.parse_args(argv)
    if getattr(args, "json_top", False):
        args.json = True
    return args.func(args) or 0


if __name__ == "__main__":
    raise SystemExit(main())
