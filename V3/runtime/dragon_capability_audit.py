"""Complete DRAGON capability audit.

Collects installed agents, skills, frameworks, runtime tools, MCP servers, Ollama
models/embeddings and optional developer services (Plane, n8n, Sonar) without
installing or starting anything. Secret files are not read.

Usage:
  python dragon_capability_audit.py --out <json> [--json]
"""
import argparse
import datetime
import json
import os
import pathlib
import shutil
import socket
import subprocess
import sys
import urllib.request

try:
    import dragon_paths
except ImportError:  # direct script execution
    sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
    import dragon_paths

V3 = pathlib.Path(__file__).resolve().parent.parent
CONFIG = pathlib.Path(os.environ.get("OPENCODE_CONFIG_DIR", pathlib.Path.home() / ".config" / "opencode"))
TOOLS = V3 / "tools"
FRAMEWORKS = V3 / "frameworks"
REGISTRY = V3 / "activation" / "tool-registry-v1.json"
OLLAMA = "http://127.0.0.1:11434"


def run(argv, timeout=30, cwd=None):
    try:
        return subprocess.run(argv, cwd=str(cwd) if cwd else None, capture_output=True,
                              text=True, encoding="utf-8", errors="replace",
                              timeout=timeout, stdin=subprocess.DEVNULL, shell=False)
    except (OSError, subprocess.TimeoutExpired):
        return None


def which(name):
    return shutil.which(name)


def skills():
    seen = {}
    for base, source in ((CONFIG / "skills", "installed"), (V3 / "global" / "skills", "source"), (V3 / "addons", "addon")):
        if not base.is_dir():
            continue
        for entry in sorted(base.iterdir()):
            f = entry / "SKILL.md"
            if not f.is_file() or entry.name in seen:
                continue
            text = f.read_text(encoding="utf-8", errors="replace")
            desc = ""
            for line in text.splitlines()[:15]:
                if line.startswith("description:"):
                    desc = line.split(":", 1)[1].strip().strip('"\'')
            seen[entry.name] = {"id": entry.name, "source": source, "bytes": len(text),
                                "description": desc}
    return list(seen.values())


def agents():
    exe = which("opencode")
    if not exe:
        return {"status": "UNAVAILABLE", "items": []}
    r = run([exe, "debug", "agents"], timeout=120)
    if not r or r.returncode != 0:
        return {"status": "UNAVAILABLE", "items": []}
    try:
        data = json.loads(r.stdout)
    except ValueError:
        return {"status": "PARSE_FAILED", "items": []}
    items = []
    for a in data:
        if not str(a.get("id", "")).startswith("dragon3-"):
            continue
        model = a.get("model")
        items.append({"id": a["id"], "mode": a.get("mode"), "steps": a.get("steps"),
                      "model": f"{model.get('providerID')}/{model.get('id')}" if isinstance(model, dict) else None,
                      "system_bytes": len(a.get("system") or ""),
                      "permissions": len(a.get("permissions") or [])})
    return {"status": "PASS", "count": len(items), "items": items}


def frameworks():
    rows = []
    if not FRAMEWORKS.is_dir():
        return rows
    for d in sorted(FRAMEWORKS.iterdir()):
        if not d.is_dir():
            continue
        skills_n = len(list(d.rglob("SKILL.md")))
        readme = next((p for p in (d / "README.md", d / "readme.md") if p.is_file()), None)
        title = ""
        if readme:
            for line in readme.read_text(encoding="utf-8", errors="replace").splitlines()[:20]:
                if line.strip():
                    title = line.strip()[:160]
                    break
        licenses = [p.name for p in (d / "LICENSE", d / "LICENSE.md", d / "COPYING") if p.is_file()]
        commit = None
        r = run(["git", "-C", str(d), "rev-parse", "--short", "HEAD"], timeout=10)
        if r and r.returncode == 0:
            commit = r.stdout.strip()
        rows.append({"name": d.name, "skills": skills_n, "readme": title,
                     "licenses": licenses, "git_commit": commit, "role": "reference-only"})
    return rows


def tools():
    rows = []
    if REGISTRY.is_file():
        try:
            for item in json.loads(REGISTRY.read_text(encoding="utf-8")):
                p = pathlib.Path(item.get("path", ""))
                rows.append({"name": item.get("name"), "path": str(p), "present": p.exists(),
                             "source": "registry"})
        except ValueError:
            pass
    ft = dragon_paths.tools_root()
    if ft.is_dir():
        for d in sorted(ft.iterdir()):
            if d.is_dir():
                rows.append({"name": d.name, "path": str(d), "present": True,
                             "source": "tools root"})
    return rows


def mcp():
    exe = which("opencode")
    configured = []
    if (CONFIG / "opencode.json").is_file():
        try:
            cfg = json.loads((CONFIG / "opencode.json").read_text(encoding="utf-8-sig"))
            configured = list(((cfg.get("mcp") or {}).get("servers") or {}).keys())
        except ValueError:
            configured = ["CONFIG_PARSE_FAILED"]
    status = []
    if exe:
        r = run([exe, "mcp", "list"], timeout=60)
        if r:
            status = [ln.strip() for ln in r.stdout.splitlines() if ln.strip()]
    project = []
    for p in (V3 / "activation").rglob(".opencode/opencode.json"):
        try:
            cfg = json.loads(p.read_text(encoding="utf-8-sig"))
            for name in ((cfg.get("mcp") or {}).get("servers") or {}):
                project.append({"server": name, "config": str(p)})
        except ValueError:
            continue
    return {"configured": configured, "status": status, "project_scoped": project}


def ollama():
    r = run(["ollama", "list"], timeout=30)
    models = []
    if r and r.returncode == 0:
        models = [ln.strip() for ln in r.stdout.splitlines() if ln.strip()]
    embedding = {"model": "nomic-embed-text:latest", "available": any("nomic-embed-text" in m for m in models),
                 "probe": "NOT_RUN"}
    if embedding["available"]:
        try:
            body = json.dumps({"model": "nomic-embed-text:latest", "input": "dragon capability probe"}).encode()
            req = urllib.request.Request(OLLAMA + "/api/embed", data=body,
                                         headers={"Content-Type": "application/json"}, method="POST")
            with urllib.request.urlopen(req, timeout=60) as resp:
                data = json.load(resp)
            vec = (data.get("embeddings") or [[]])[0]
            embedding["probe"] = "PASS"
            embedding["dimensions"] = len(vec)
        except (OSError, ValueError, KeyError) as exc:
            embedding["probe"] = "BLOCKED: " + str(exc)[:200]
    return {"models": models, "embedding": embedding}


def services():
    names = ["plane", "n8n", "sonar-scanner", "sonar", "semgrep", "gitleaks", "trivy"]
    commands = {n: which(n) for n in names}
    ports = {}
    for port in (3000, 5678, 9000, 9001):
        s = socket.socket()
        s.settimeout(0.4)
        try:
            s.connect(("127.0.0.1", port))
            ports[str(port)] = "OPEN"
        except OSError:
            ports[str(port)] = "CLOSED"
        finally:
            s.close()
    docker = {"available": bool(which("docker")), "images": [], "containers": []}
    if docker["available"]:
        r = run(["docker", "images", "--format", "{{.Repository}}:{{.Tag}}"], timeout=15)
        if r and r.returncode == 0:
            docker["images"] = [x for x in r.stdout.splitlines() if x][:80]
        r = run(["docker", "ps", "-a", "--format", "{{.Names}}|{{.Image}}|{{.Status}}"], timeout=15)
        if r and r.returncode == 0:
            docker["containers"] = [x for x in r.stdout.splitlines() if x][:40]
    return {"commands": commands, "ports": ports, "docker": docker}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(V3 / "missions" / "MISSION-004" / "COMPLETE_CAPABILITY_INVENTORY.json"))
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()
    skill_list = skills()
    agent_data = agents()
    fw = frameworks()
    tool_list = tools()
    mcp_data = mcp()
    ollama_data = ollama()
    svc = services()
    total_skill_bytes = sum(s["bytes"] for s in skill_list)
    out = {
        "schema": "dragon3-capability-inventory/1",
        "generated_at": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "environment": {"opencode": (run([which("opencode") or "opencode", "--version"], 20) or type("X", (), {"stdout": ""})()).stdout.strip(),
                        "node": (run([which("node") or "node", "--version"], 20) or type("X", (), {"stdout": ""})()).stdout.strip(),
                        "python": sys.version.split()[0]},
        "agents": agent_data,
        "skills": {"count": len(skill_list), "total_bytes": total_skill_bytes, "items": skill_list},
        "frameworks": {"count": len(fw), "items": fw},
        "tools": tool_list,
        "mcp": mcp_data,
        "ollama": ollama_data,
        "services": svc,
        "runtime_utilities": sorted(p.name for p in (V3 / "runtime").glob("*.py")),
        "classification_notes": {
            "ACTIVE_NATIVE": "OpenCode agent/skill/MCP used directly",
            "ACTIVE_RUNTIME": "local CLI/script invoked explicitly",
            "PROJECT_SCOPED": "MCP or config present only in a project",
            "REFERENCE_ONLY": "upstream source, not activated",
            "BLOCKED": "known missing dependency/module",
            "REDUNDANT": "overlapping or superseded component",
            "NOT_INSTALLED": "no local installation found",
            "NOT_VERIFIED": "installed but not exercised"
        }
    }
    path = pathlib.Path(args.out)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(out, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    if args.json:
        print(json.dumps(out, indent=2, ensure_ascii=False))
    else:
        print(f"agents={agent_data.get('count', 0)} skills={len(skill_list)} "
              f"frameworks={len(fw)} tools={len(tool_list)} mcp_config={len(mcp_data['configured'])} "
              f"embed={ollama_data['embedding']['probe']}")
        print(path)
    return 0


if __name__ == "__main__":
    sys.exit(main())
