"""DRAGON capability probe and router.

Reports what is actually installed and connected, maps task types to the right
tools, and can add opt-in project-scoped Serena or Blender MCP entries.

No model calls, no credential reads, no network calls except the local OpenCode API.

Usage:
  python dragon_capabilities.py probe [--out FILE] [--json]
  python dragon_capabilities.py recommend --task frontend
  python dragon_capabilities.py scaffold-mcp --kind serena --project DIR [--write]
"""
import argparse
import datetime
import json
import os
import pathlib
import shutil
import subprocess
import sys

try:
    import dragon_paths
except ImportError:  # direct script execution
    sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
    import dragon_paths

V3 = pathlib.Path(__file__).resolve().parent.parent
CONFIG = pathlib.Path(os.environ.get("OPENCODE_CONFIG_DIR", pathlib.Path.home() / ".config" / "opencode"))
OPENCODE = shutil.which("opencode")

TOOLS = {
    "playwright_mcp": {"kind": "mcp-local", "path": V3 / "tools/npm/node_modules/@playwright/mcp/cli.js",
                       "use": "browser automation and UI tests"},
    "chrome_devtools": {"kind": "mcp-local", "path": V3 / "tools/npm/node_modules/chrome-devtools-mcp/out/Default/gen/src/bin/chrome-devtools-mcp.js",
                        "use": "performance traces and browser debugging"},
    "context7": {"kind": "mcp-remote", "path": None, "use": "current library documentation"},
    "serena": {"kind": "mcp-local", "path": V3 / "frameworks/serena/.venv/Scripts/serena.exe",
               "use": "semantic code navigation"},
    "blender": {"kind": "mcp-local", "path": V3 / "tools/blender/blender-4.5.17-windows-x64/blender.exe",
                "use": "3D creation and inspection"},
    "grasp": {"kind": "mcp-local", "path": dragon_paths.grasp_mcp_cli(),
              "use": "architecture, dependency graph and change impact (opt-in)"},
    "gltf_transform": {"kind": "cli", "path": V3 / "tools/npm/node_modules/@gltf-transform/cli/bin/cli.js",
                       "use": "GLB/glTF optimization"},
    "playwright_test": {"kind": "cli", "path": V3 / "tools/npm/node_modules/@playwright/test/cli.js",
                        "use": "headless browser tests"},
    "lighthouse": {"kind": "cli", "path": V3 / "tools/npm/node_modules/lighthouse/cli/index.js",
                   "use": "performance and best-practice audit"},
    "axe_playwright": {"kind": "package", "path": V3 / "tools/npm/node_modules/@axe-core/playwright/package.json",
                       "use": "accessibility checks"},
    "promptfoo": {"kind": "cli", "path": V3 / "tools/npm/node_modules/promptfoo/dist/src/entrypoint.js",
                  "use": "AI evaluation"},
    "openspec": {"kind": "cli", "path": V3 / "tools/npm/node_modules/@fission-ai/openspec/bin/openspec.js",
                 "use": "spec-driven development"},
    "gitleaks": {"kind": "security", "path": V3 / "tools/security/gitleaks-v8.30.1/gitleaks.exe",
                 "use": "secret scanning"},
    "trivy": {"kind": "security", "path": V3 / "tools/security/trivy-v0.76.2/trivy.exe",
              "use": "dependency and config scanning"},
    "visual_critic": {"kind": "local-model", "path": V3 / "runtime/visual_critic.py",
                      "use": "advisory visual review with qwen3.5:9b-q4_K_M"},
}

TASK_MAP = {
    "frontend": ["playwright_mcp", "playwright_test", "chrome_devtools", "lighthouse", "axe_playwright", "visual_critic"],
    "fullstack": ["serena", "playwright_mcp", "playwright_test", "context7"],
    "code-nav": ["serena"],
    "research": ["context7", "serena"],
    "3d": ["blender", "gltf_transform", "visual_critic", "playwright_mcp"],
    "ai": ["promptfoo", "serena"],
    "security": ["gitleaks", "trivy"],
    "spec": ["openspec"],
    "performance": ["chrome_devtools", "lighthouse", "playwright_test"],
    "accessibility": ["axe_playwright", "playwright_test"],
}


def run(argv, timeout=60, cwd=None):
    try:
        return subprocess.run(argv, capture_output=True, text=True, encoding="utf-8",
                              errors="replace", timeout=timeout, stdin=subprocess.DEVNULL,
                              shell=False, cwd=cwd)
    except (OSError, subprocess.TimeoutExpired):
        return None


def mcp_status():
    if not OPENCODE:
        return {}
    r = run([OPENCODE, "api", "get", "/api/mcp"], timeout=30)
    if not r or r.returncode != 0:
        return {}
    try:
        data = json.loads(r.stdout).get("data") or []
    except ValueError:
        return {}
    return {d.get("name"): (d.get("status") or {}).get("status", "unknown") for d in data}


def skills():
    seen = {}
    for base in (CONFIG / "skills", V3 / "global" / "skills", V3 / "addons"):
        if not base.is_dir():
            continue
        for entry in sorted(base.iterdir()):
            f = entry / "SKILL.md"
            if not f.is_file() or entry.name in seen:
                continue
            desc, name = "", entry.name
            for line in f.read_text(encoding="utf-8").splitlines()[:15]:
                if line.startswith("name:"):
                    name = line.split(":", 1)[1].strip()
                elif line.startswith("description:"):
                    desc = line.split(":", 1)[1].strip().strip('"\'')
            seen[entry.name] = {"id": entry.name, "name": name, "description": desc,
                                "source": base.name}
    return list(seen.values())


def probe():
    status = mcp_status()
    tools = {}
    for key, meta in TOOLS.items():
        p = meta["path"]
        present = bool(p and pathlib.Path(p).exists())
        version = None
        if key == "serena" and present:
            r = run([str(p), "--version"], timeout=60)
            if r and r.stdout.strip():
                version = r.stdout.strip().splitlines()[0]
        elif key == "blender" and present:
            r = run([str(p), "--version"], timeout=60)
            if r and r.stdout.strip():
                version = r.stdout.strip().splitlines()[0]
        elif p and pathlib.Path(p).suffix == ".json" and present:
            try:
                version = json.loads(pathlib.Path(p).read_text(encoding="utf-8")).get("version")
            except ValueError:
                pass
        tools[key] = {"kind": meta["kind"], "present": present, "path": str(p) if p else None,
                      "version": version, "use": meta["use"]}
    for name, state in status.items():
        short = {"dragon-playwright": "playwright_mcp",
                 "dragon-chrome-devtools": "chrome_devtools",
                 "dragon-context7": "context7"}.get(name, name.replace("dragon-", ""))
        if short in tools:
            tools[short]["mcp_status"] = state
            if short == "context7":
                tools[short]["present"] = state == "connected"
    frameworks = []
    froot = V3 / "frameworks"
    if froot.is_dir():
        for d in sorted(froot.iterdir()):
            if d.is_dir():
                frameworks.append({"name": d.name, "skills": len(list(d.rglob("SKILL.md"))),
                                   "role": "reference-only"})
    return {
        "schema": "dragon3-capability-map/2",
        "generated_at": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "tools": tools,
        "mcp_connected": {k: v for k, v in status.items()},
        "skills": skills(),
        "frameworks": frameworks,
        "routing": TASK_MAP,
        "notes": [
            "present means the path exists now; mcp_status is transport evidence only.",
            "Framework directories are reference sources, not active integrations.",
        ],
    }


def recommend(task, caps):
    ids = TASK_MAP.get(task)
    if not ids:
        return {"task": task, "status": "UNKNOWN_TASK", "available_tasks": sorted(TASK_MAP)}
    rows = []
    for i in ids:
        t = caps["tools"].get(i, {})
        rows.append({"id": i, "present": t.get("present", False),
                     "mcp_status": t.get("mcp_status"), "path": t.get("path"),
                     "use": t.get("use")})
    missing = [r["id"] for r in rows if not r["present"]]
    return {"task": task, "status": "READY" if not missing else "PARTIAL",
            "tools": rows, "missing": missing}


def scaffold_mcp(kind, project, write):
    cfg_path = project / ".opencode" / "opencode.json"
    if cfg_path.is_file():
        cfg = json.loads(cfg_path.read_text(encoding="utf-8-sig"))
    else:
        cfg = {"$schema": "https://opencode.ai/config.json"}
    servers = cfg.setdefault("mcp", {}).setdefault("servers", {})
    if kind == "serena":
        exe = V3 / "frameworks/serena/.venv/Scripts/serena.exe"
        if not exe.exists():
            raise RuntimeError("serena executable missing")
        entry = {"type": "local", "protocol": "legacy", "command": [
            str(exe), "start-mcp-server", "--context", "ide", "--project", str(project),
            "--open-web-dashboard", "false"]}
        name = "dragon-serena"
        version = "2.1.1"
    elif kind == "blender":
        new_python = V3 / "frameworks/blender-mcp-2.5.0/.venv/Scripts/python.exe"
        launcher = V3 / "activation/blender-smoke/launch-mcp.py"
        legacy_python = V3 / "frameworks/blender-mcp/.venv/Scripts/python.exe"
        if new_python.is_file():
            entry = {"type": "local", "command": [str(new_python), "-m", "blender_mcp"],
                     "environment": {"BLENDER_MCP_SAFE_MODE": "1", "DISABLE_TELEMETRY": "true",
                                     "BLENDER_HOST": "127.0.0.1", "BLENDER_PORT": "9876"}}
            version = "2.5.0"
        elif os.environ.get("DRAGON_ALLOW_LEGACY_BLENDER") == "1" and launcher.exists() and legacy_python.exists():
            entry = {"type": "local", "protocol": "legacy", "command": [str(legacy_python), str(launcher)]}
            version = "2.4.0-LEGACY-DIAGNOSTIC"
        else:
            raise RuntimeError("Blender MCP 2.5.0 is required; legacy 2.4.0 is known broken. "
                               "Set DRAGON_ALLOW_LEGACY_BLENDER=1 only for explicit diagnosis.")
        name = "dragon-blender"
    elif kind == "grasp":
        cli = dragon_paths.grasp_mcp_cli()
        if not cli.is_file():
            raise RuntimeError("GRASP MCP build missing")
        entry = {"type": "local", "command": [shutil.which("node") or "node", str(cli)]}
        name = "dragon-grasp"
        version = "3.21.0"
    else:
        raise RuntimeError("kind must be serena, blender or grasp")
    changed = servers.get(name) != entry
    servers[name] = entry
    if write:
        cfg_path.parent.mkdir(parents=True, exist_ok=True)
        cfg_path.write_text(json.dumps(cfg, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return {"status": "WRITTEN" if write else "DRY_RUN", "name": name, "version": version,
            "changed": changed, "config": str(cfg_path), "entry": entry,
            "note": ("Blender MCP requires Blender with the addon listening on 127.0.0.1:9876."
                     if kind == "blender" else
                     "GRASP adds 150 tools; enable only for architecture-heavy projects."
                     if kind == "grasp" else
                     "Serena starts a language server for this project.")}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="command", required=True)
    p = sub.add_parser("probe")
    p.add_argument("--out", default=str(V3 / "activation" / "capability-map-v2.json"))
    p.add_argument("--json", action="store_true")
    r = sub.add_parser("recommend")
    r.add_argument("--task", required=True)
    r.add_argument("--json", action="store_true")
    s = sub.add_parser("scaffold-mcp")
    s.add_argument("--kind", required=True, choices=["serena", "blender", "grasp"])
    s.add_argument("--project", required=True)
    s.add_argument("--write", action="store_true")
    args = ap.parse_args()
    try:
        if args.command == "scaffold-mcp":
            project = pathlib.Path(args.project).resolve(strict=True)
            print(json.dumps(scaffold_mcp(args.kind, project, args.write), indent=2))
            return 0
        caps = probe()
        if args.command == "probe":
            out = pathlib.Path(args.out)
            out.parent.mkdir(parents=True, exist_ok=True)
            out.write_text(json.dumps(caps, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
            if args.json:
                print(json.dumps(caps, indent=2))
            else:
                present = sum(1 for t in caps["tools"].values() if t["present"])
                print(f"tools_present={present}/{len(caps['tools'])} "
                      f"mcp_connected={len(caps['mcp_connected'])} skills={len(caps['skills'])} "
                      f"frameworks={len(caps['frameworks'])}")
                print(f"capability_map={out}")
            return 0
        if args.command == "recommend":
            rec = recommend(args.task, caps)
            if args.json:
                print(json.dumps(rec, indent=2))
            else:
                print(f"{rec['task']}: {rec['status']} missing={rec['missing']}")
                for t in rec.get("tools", []):
                    print(f"- {t['id']} present={t['present']} mcp={t['mcp_status']} :: {t['use']}")
            return 0
    except (RuntimeError, OSError, ValueError) as exc:
        print(json.dumps({"status": "BLOCKED", "reason": str(exc)}))
        return 2
    return 2


if __name__ == "__main__":
    sys.exit(main())
