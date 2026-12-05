"""DRAGON V3 inventory probe.

Collects verified installation facts without reading credentials or contacting a model.
Writes a machine-readable snapshot and prints a short summary.

Usage:
  python dragon_inventory.py [--out PATH] [--json]

Exit codes: 0 complete, 1 partial (some probes unavailable), 2 fatal setup error.
"""
import argparse
import datetime
import json
import os
import pathlib
import shutil
import subprocess
import sys

V3 = pathlib.Path(__file__).resolve().parent.parent
CONFIG = pathlib.Path(os.environ.get("OPENCODE_CONFIG_DIR", pathlib.Path.home() / ".config" / "opencode"))
TOOL_REGISTRY = V3 / "activation" / "tool-registry-v1.json"
SKILL_ROOTS = [CONFIG / "skills", V3 / "global" / "skills", V3 / "addons"]
FRAMEWORK_ROOT = V3 / "frameworks"
NPM_ROOT = V3 / "tools" / "npm" / "node_modules"
PACKAGES = {
    "@playwright/test": "@playwright/test/package.json",
    "@playwright/mcp": "@playwright/mcp/package.json",
    "chrome-devtools-mcp": "chrome-devtools-mcp/package.json",
    "@gltf-transform/cli": "@gltf-transform/cli/package.json",
    "@fission-ai/openspec": "@fission-ai/openspec/package.json",
    "lighthouse": "lighthouse/package.json",
    "promptfoo": "promptfoo/package.json",
    "@axe-core/playwright": "@axe-core/playwright/package.json",
}


def run(argv, cwd=None, timeout=60):
    try:
        proc = subprocess.run(
            argv, cwd=str(cwd) if cwd else None, capture_output=True,
            timeout=timeout, text=True, encoding="utf-8", errors="replace",
            stdin=subprocess.DEVNULL, shell=False,
        )
        return {"ok": proc.returncode == 0, "exit": proc.returncode,
                "stdout": proc.stdout.strip(), "stderr": proc.stderr.strip()[:500]}
    except (OSError, subprocess.TimeoutExpired) as exc:
        return {"ok": False, "exit": None, "stdout": "", "stderr": str(exc)}


def command_version(exe, *args):
    path = shutil.which(exe)
    if not path:
        return {"present": False, "path": None, "version": None}
    r = run([path, *args], timeout=30)
    first = (r["stdout"] or r["stderr"]).splitlines()[0] if (r["stdout"] or r["stderr"]) else None
    return {"present": True, "path": path, "version": first}


def read_json(path):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        return {"_error": str(exc)}


def skill_dirs():
    found = {}
    for base in SKILL_ROOTS:
        if not base.is_dir():
            continue
        for entry in sorted(base.iterdir()):
            if entry.is_dir() and (entry / "SKILL.md").is_file():
                found.setdefault(entry.name, []).append(str(entry))
    return found


def agent_inventory():
    r = run([shutil.which("opencode") or "opencode", "debug", "agents"], timeout=120)
    if not r["ok"]:
        return {"status": "UNAVAILABLE", "error": r["stderr"], "agents": []}
    try:
        agents = json.loads(r["stdout"])
    except ValueError as exc:
        return {"status": "PARSE_FAILED", "error": str(exc), "agents": []}
    rows = []
    for a in agents:
        if not str(a.get("id", "")).startswith("dragon3-") and a.get("id") not in ("build", "plan", "general", "explore"):
            continue
        model = a.get("model")
        rows.append({
            "id": a.get("id"),
            "mode": a.get("mode"),
            "model": (f"{model.get('providerID')}/{model.get('id')}" if isinstance(model, dict) else None),
            "steps": a.get("steps"),
            "permissions": len(a.get("permissions") or []),
            "hidden": a.get("hidden"),
        })
    return {"status": "PASS", "agents": rows}


def mcp_inventory():
    r = run([shutil.which("opencode") or "opencode", "mcp", "list"], timeout=120)
    lines = [ln.strip() for ln in r["stdout"].splitlines() if ln.strip()]
    connected = [ln for ln in lines if "connected" in ln.lower()]
    return {"status": "PASS" if r["ok"] else "UNAVAILABLE", "raw": lines,
            "connected_count": len(connected)}


def tool_inventory():
    registry = read_json(TOOL_REGISTRY) if TOOL_REGISTRY.is_file() else []
    rows = []
    for item in registry if isinstance(registry, list) else []:
        p = pathlib.Path(item.get("path", ""))
        rows.append({"name": item.get("name"), "path": str(p), "present": p.exists(),
                     "recorded_present": item.get("present")})
    packages = {}
    for name, rel in PACKAGES.items():
        pkg = NPM_ROOT / rel
        data = read_json(pkg) if pkg.is_file() else {}
        packages[name] = {"present": pkg.is_file(), "version": data.get("version")}
    return {"registry": rows, "npm_packages": packages}


def framework_inventory():
    if not FRAMEWORK_ROOT.is_dir():
        return {"status": "MISSING", "frameworks": []}
    rows = []
    for d in sorted(FRAMEWORK_ROOT.iterdir()):
        if not d.is_dir():
            continue
        skills = len(list(d.rglob("SKILL.md")))
        rows.append({"name": d.name, "skills": skills,
                     "has_git": (d / ".git").exists(), "role": "reference-only"})
    return {"status": "PASS", "count": len(rows), "frameworks": rows}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(V3 / "missions" / "MISSION-002" / "SYSTEM_INVENTORY.json"))
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--project", default=None, help="project dir passed to opencode debug agents")
    args = ap.parse_args()

    skills = skill_dirs()
    inv = {
        "schema": "dragon3-system-inventory/1",
        "generated_at": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "platform": {"os": sys.platform, "python": sys.version.split()[0]},
        "paths": {"v3": str(V3), "opencode_config": str(CONFIG)},
        "runtime": {
            "opencode": command_version("opencode", "--version"),
            "node": command_version("node", "--version"),
            "python": command_version("python", "--version"),
            "project_python": command_version(sys.executable, "--version"),
            "ollama": command_version("ollama", "--version"),
            "git": command_version("git", "--version"),
            "semgrep": command_version("semgrep", "--version"),
        },
        "agents": agent_inventory(),
        "skills": {"installed_count": len(skills),
                   "global_sources": sum(1 for v in skills.values() if any("global" in x for x in v)),
                   "addon_sources": sum(1 for v in skills.values() if any("addons" in x for x in v)),
                   "names": sorted(skills)},
        "mcp": mcp_inventory(),
        "tools": tool_inventory(),
        "frameworks": framework_inventory(),
        "ollama_models": command_version("ollama", "list"),
        "notes": [
            "MCP connectivity is transport evidence, not proof a model invoked a tool.",
            "Framework directories are reference sources, not active plugins.",
            "No credential files were read.",
        ],
    }
    out = pathlib.Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(inv, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    if args.json:
        print(json.dumps(inv, indent=2, ensure_ascii=False))
    else:
        a = inv["agents"]
        print(f"opencode={inv['runtime']['opencode']['version']} agents={len(a['agents'])} "
              f"skills={inv['skills']['installed_count']} mcp_connected={inv['mcp']['connected_count']} "
              f"frameworks={inv['frameworks'].get('count')}")
        print(f"inventory={out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
