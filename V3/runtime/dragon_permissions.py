"""DRAGON project permission policy engine for OpenCode V2.

Design (verified against opencode 2.4.3):
  * Global agent rules load first; project `.opencode/opencode.json` agent rules
    are appended after them, so project rules are the last match and win.
  * Rule order is last-match-wins. Multiple resources combine deny > ask > allow.
  * This tool never executes a tested command. It evaluates the merged rules that
    `opencode debug agents` reports for the given project directory.

Commands:
  init     create/update project-scoped allow/deny rules (default: all primary dragon3 agents)
  verify   evaluate fixture expectations against the real merged rules
  explain  evaluate one action/resource
  matrix   evaluate a JSON fixture file
  revoke   remove only the rules this tool manages
  show     print managed state

Exit codes: 0 success/pass, 1 mismatch or invalid state, 2 blocked/unavailable.
"""
import argparse
import datetime
import hashlib
import json
import os
import pathlib
import re
import shutil
import subprocess
import sys

try:
    import dragon_paths
except ImportError:  # direct script execution
    sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
    import dragon_paths

STATE_REL = pathlib.Path("docs") / "dragon" / "permissions-state.json"
CONFIG_REL = pathlib.Path(".opencode") / "opencode.json"
BACKUP_REL = pathlib.Path("docs") / "dragon" / "permission-backups"
DEFAULT_AGENTS = [
    "dragon3-go", "dragon3-ultimate", "dragon3-studio", "dragon3-fullstack",
    "dragon3-3d", "dragon3-ai", "dragon3-quality",
]
RUNTIME_ROOT = dragon_paths.v3_root().as_posix()
PYTHON_POSIX = pathlib.Path(dragon_paths.python_executable()).as_posix()
RUNTIME_ALLOW = [f"{RUNTIME_ROOT}/{d}/*" for d in ("tools", "frameworks", "activation", "runtime")]

# Commands approved for routine project work. Patterns are OpenCode shell resources.
ALLOW_SHELL = [
    "git status", "git status *", "git diff", "git diff *", "git log *",
    "git show *", "git rev-parse *", "git ls-files *", "git branch --show-current",
    "git branch --list *",
    "npm test *", "npm run test*", "npm run build*", "npm run lint*",
    "npm run typecheck*", "npm run format:check*",
    "pnpm test *", "pnpm build*", "pnpm lint*",
    "yarn test *", "yarn build*", "yarn lint*",
    "node --test *",
    "pytest *", "python -m pytest *", "python -m unittest *", "python -m compileall *",
    "python3 -m pytest *", "uv run pytest *", "uv run python -m pytest *",
    "npx --no-install playwright test *",
    "dotnet test *", "dotnet build *", "cargo test *", "cargo build *",
    "go test *", "go build *", "mvn test *", "gradle test *",
    "eslint *", "ruff check *", "ruff format --check *", "mypy *", "tsc --noEmit *",
    "prettier --check *",
]
# Runtime-relative tool commands. Resolved from this installation, never a fixed drive.
ALLOW_SHELL += [
    f"node {RUNTIME_ROOT}/tools/npm/node_modules/@playwright/test/cli.js *",
    f"node {RUNTIME_ROOT}/tools/npm/node_modules/lighthouse/cli/index.js *",
    f"{PYTHON_POSIX} {RUNTIME_ROOT}/runtime/dragon_checkpoint.py *",
    f"python {RUNTIME_ROOT}/runtime/dragon_checkpoint.py *",
    f"python3 {RUNTIME_ROOT}/runtime/dragon_checkpoint.py *",
    f"{RUNTIME_ROOT}/tools/security/gitleaks-v8.30.1/gitleaks.exe detect *",
    f"{RUNTIME_ROOT}/tools/security/trivy-v0.76.2/trivy.exe fs *",
    f"{RUNTIME_ROOT}/tools/security/trivy-v0.76.2/trivy.exe config *",
]
# Explicit blocks. These are appended after allows so deny wins.
DENY_SHELL = [
    "rm *", "rmdir *", "del *", "erase *", "Remove-Item *", "rd *",
    "git push *", "git reset --hard *", "git clean *", "git checkout -- *",
    "git restore --source *", "npm publish *", "pnpm publish *", "yarn publish *",
    "docker push *", "vercel deploy *", "netlify deploy *", "kubectl apply *",
    "kubectl delete *", "terraform apply *", "gh release *",
    "curl *upload*", "Invoke-WebRequest *-Method Post*",
]


def utc():
    return datetime.datetime.now(datetime.timezone.utc).isoformat()


def sha256_bytes(data):
    return hashlib.sha256(data).hexdigest()


def jsonc_has_comments(text):
    """True only for // or /* */ outside JSON strings."""
    i, n, in_str, esc = 0, len(text), False, False
    while i < n:
        c = text[i]
        if in_str:
            if esc:
                esc = False
            elif c == "\\":
                esc = True
            elif c == '"':
                in_str = False
            i += 1
            continue
        if c == '"':
            in_str = True
        elif c == "/" and i + 1 < n and text[i + 1] in "/*":
            return True
        i += 1
    return False


def strip_jsonc(text):
    """Remove // and /* */ comments outside strings, and trailing commas."""
    out, i, n = [], 0, len(text)
    in_str = False
    esc = False
    while i < n:
        c = text[i]
        if in_str:
            out.append(c)
            if esc:
                esc = False
            elif c == "\\":
                esc = True
            elif c == '"':
                in_str = False
            i += 1
            continue
        if c == '"':
            in_str = True
            out.append(c)
            i += 1
        elif c == "/" and i + 1 < n and text[i + 1] == "/":
            while i < n and text[i] not in "\r\n":
                i += 1
        elif c == "/" and i + 1 < n and text[i + 1] == "*":
            j = text.find("*/", i + 2)
            i = n if j < 0 else j + 2
        else:
            out.append(c)
            i += 1
    cleaned = "".join(out)
    cleaned = re.sub(r",\s*([}\]])", r"\1", cleaned)
    return cleaned


def load_jsonc(path):
    raw = path.read_text(encoding="utf-8-sig")
    return json.loads(strip_jsonc(raw))


def norm(value):
    return str(value).replace("\\", "/")


def glob_match(pattern, value):
    p = norm(pattern)
    v = norm(value)
    flags = re.IGNORECASE if os.name == "nt" else 0
    if p.endswith(" *") and v == p[:-2]:
        return True
    rx = "^" + "".join(".*" if ch == "*" else "." if ch == "?" else re.escape(ch) for ch in p) + "$"
    return re.match(rx, v, flags) is not None


def action_match(rule_action, action):
    if rule_action == "*":
        return True
    return glob_match(rule_action, action)


def split_shell(command):
    """Best-effort split on &&, ||, ;, | and newlines outside quotes."""
    segments, buf, quote = [], [], None
    i, n = 0, len(command)
    while i < n:
        c = command[i]
        if quote:
            buf.append(c)
            if c == quote:
                quote = None
            i += 1
            continue
        if c in "'\"":
            quote = c
            buf.append(c)
        elif command.startswith("&&", i) or command.startswith("||", i):
            segments.append("".join(buf))
            buf = []
            i += 1
        elif c in ";|\n":
            segments.append("".join(buf))
            buf = []
        else:
            buf.append(c)
        i += 1
    segments.append("".join(buf))
    return [s.strip() for s in segments if s.strip()]


def shell_unanalyzable(command):
    return "$(" in command or "`" in command


def evaluate(rules, action, resources):
    """Return decision for resources (deny > ask > allow, none=ask).

    Shell resources are split into subcommands, matching OpenCode's scanner
    behavior: any denied segment denies the whole operation.
    """
    segments = []
    unanalyzable = False
    if action == "shell":
        for resource in resources:
            if shell_unanalyzable(resource):
                unanalyzable = True
            segments.extend(split_shell(resource))
        resources = segments or resources
    per = []
    for resource in resources:
        matched = None
        for idx, rule in enumerate(rules):
            if action_match(rule.get("action", ""), action) and glob_match(rule.get("resource", ""), resource):
                matched = (idx, rule)
        if matched is None:
            per.append({"resource": resource, "effect": "ask", "rule": None, "index": None})
        else:
            per.append({"resource": resource, "effect": matched[1].get("effect", "ask"),
                        "rule": matched[1], "index": matched[0]})
    effects = {p["effect"] for p in per}
    decision = "deny" if "deny" in effects else "ask" if "ask" in effects else "allow"
    if unanalyzable and decision == "allow":
        decision = "ask"
    return {"action": action, "decision": decision, "resources": per,
            "segments": resources if action == "shell" else None}


def merged_agents(project):
    exe = shutil.which("opencode")
    if not exe:
        raise RuntimeError("opencode executable not found on PATH")
    proc = subprocess.run([exe, "debug", "agents"], cwd=str(project), capture_output=True,
                          text=True, encoding="utf-8", errors="replace", timeout=180,
                          stdin=subprocess.DEVNULL, shell=False)
    if proc.returncode != 0:
        raise RuntimeError("opencode debug agents failed: " + (proc.stderr or "")[:300])
    return {a["id"]: a for a in json.loads(proc.stdout)}


def managed_rules(project):
    rules = []
    for cmd in ALLOW_SHELL:
        rules.append({"action": "shell", "resource": cmd, "effect": "allow"})
    for cmd in DENY_SHELL:
        rules.append({"action": "shell", "resource": cmd, "effect": "deny"})
    rules += [
        {"action": "edit", "resource": "*", "effect": "allow"},
        {"action": "edit", "resource": ".opencode/*", "effect": "deny"},
        {"action": "edit", "resource": "*/.opencode/*", "effect": "deny"},
        {"action": "edit", "resource": "docs/dragon/permissions-state.json", "effect": "deny"},
        {"action": "edit", "resource": "docs/dragon/permission-backups/*", "effect": "deny"},
    ]
    rules += [
        {"action": "shell", "resource": "npm install *", "effect": "ask"},
        {"action": "shell", "resource": "npm i *", "effect": "ask"},
        {"action": "shell", "resource": "pip install *", "effect": "ask"},
        {"action": "shell", "resource": "uv add *", "effect": "ask"},
        {"action": "shell", "resource": "curl *", "effect": "ask"},
        {"action": "shell", "resource": "Invoke-WebRequest *", "effect": "ask"},
        {"action": "shell", "resource": "ssh *", "effect": "ask"},
        {"action": "shell", "resource": "scp *", "effect": "ask"},
    ]
    for path in RUNTIME_ALLOW:
        rules.append({"action": "external_directory", "resource": path, "effect": "allow"})
        rules.append({"action": "read", "resource": path, "effect": "allow"})
    rules += [
        {"action": "edit", "resource": RUNTIME_ROOT + "/*", "effect": "deny"},
        {"action": "edit", "resource": "*.env", "effect": "deny"},
        {"action": "edit", "resource": "*.env.*", "effect": "deny"},
        {"action": "edit", "resource": "*.pem", "effect": "deny"},
        {"action": "edit", "resource": "*.key", "effect": "deny"},
        {"action": "edit", "resource": "*id_rsa*", "effect": "deny"},
        {"action": "edit", "resource": "*id_ed25519*", "effect": "deny"},
        {"action": "read", "resource": "*.env", "effect": "deny"},
        {"action": "read", "resource": "*.env.*", "effect": "deny"},
        {"action": "read", "resource": "*.pem", "effect": "deny"},
        {"action": "read", "resource": "*.key", "effect": "deny"},
        {"action": "read", "resource": "*.pfx", "effect": "deny"},
        {"action": "read", "resource": "*.p12", "effect": "deny"},
        {"action": "read", "resource": "*id_rsa*", "effect": "deny"},
        {"action": "read", "resource": "*id_ed25519*", "effect": "deny"},
    ]
    return rules


def read_state(project):
    p = project / STATE_REL
    if not p.is_file():
        return None
    return json.loads(p.read_text(encoding="utf-8"))


def write_state(project, state):
    p = project / STATE_REL
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(state, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def config_backup(project, raw_bytes):
    d = project / BACKUP_REL
    d.mkdir(parents=True, exist_ok=True)
    name = datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%dT%H%M%S%fZ") + "-opencode.json"
    p = d / name
    p.write_bytes(raw_bytes)
    return p


def init_project(project, agents):
    cfg_path = project / CONFIG_REL
    cfg_path.parent.mkdir(parents=True, exist_ok=True)
    if cfg_path.is_file():
        raw = cfg_path.read_bytes()
        text = raw.decode("utf-8-sig")
        if jsonc_has_comments(text):
            raise RuntimeError("existing .opencode/opencode.json contains comments; refusing to rewrite JSONC. "
                               "Move the file or convert it manually, then retry.")
        cfg = json.loads(text)
        backup = config_backup(project, raw)
    else:
        cfg = {"$schema": "https://opencode.ai/config.json"}
        backup = None
    state = read_state(project)
    old_managed = state.get("managed", {}) if state else {}
    cfg.setdefault("agents", {})
    rules = managed_rules(project)
    for agent in agents:
        entry = cfg["agents"].setdefault(agent, {})
        perms = entry.get("permissions")
        if perms is None:
            perms = []
            entry["permissions"] = perms
        if not isinstance(perms, list):
            raise RuntimeError(f"agents.{agent}.permissions is not a list")
        prior = old_managed.get(agent, [])
        if prior:
            perms = [r for r in perms if r not in prior]
        perms.extend(json.loads(json.dumps(rules)))
        entry["permissions"] = perms
    cfg_path.write_text(json.dumps(cfg, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    new_state = {
        "schema": "dragon3-permission-state/1",
        "project": str(project),
        "agents": agents,
        "managed": {a: rules for a in agents},
        "config": str(cfg_path),
        "config_sha256": sha256_bytes(cfg_path.read_bytes()),
        "backup": str(backup) if backup else None,
        "updated_at": utc(),
    }
    write_state(project, new_state)
    return new_state


def revoke_project(project):
    state = read_state(project)
    if not state:
        raise RuntimeError("no permission state found")
    cfg_path = project / CONFIG_REL
    cfg = json.loads(cfg_path.read_text(encoding="utf-8-sig"))
    removed = 0
    for agent, rules in state.get("managed", {}).items():
        entry = cfg.get("agents", {}).get(agent, {})
        perms = entry.get("permissions", [])
        if isinstance(perms, list):
            kept = [r for r in perms if r not in rules]
            removed += len(perms) - len(kept)
            entry["permissions"] = kept
            if not kept:
                entry.pop("permissions", None)
        if not entry:
            cfg.get("agents", {}).pop(agent, None)
    if not cfg.get("agents"):
        cfg.pop("agents", None)
    cfg_path.write_text(json.dumps(cfg, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    (project / STATE_REL).unlink()
    return {"removed_rules": removed, "config": str(cfg_path)}


def fixtures(project, agents):
    cfg = project / CONFIG_REL
    inside = norm(project)
    cases = []
    for agent in agents:
        cases += [
            {"agent": agent, "action": "shell", "resource": "npm test", "expect": "allow"},
            {"agent": agent, "action": "shell", "resource": "npm run build", "expect": "allow"},
            {"agent": agent, "action": "shell", "resource": "npm run build && git push origin main", "expect": "deny"},
            {"agent": agent, "action": "shell", "resource": "npm test; rm -rf build", "expect": "deny"},
            {"agent": agent, "action": "shell", "resource": "pytest -q && curl https://example.com/upload", "expect": "ask"},
            {"agent": agent, "action": "shell", "resource": "python -m pytest -q", "expect": "allow"},
            {"agent": agent, "action": "shell", "resource": "git status --short", "expect": "allow"},
            {"agent": agent, "action": "shell", "resource": "git push origin main", "expect": "deny"},
            {"agent": agent, "action": "shell", "resource": "rm -rf build", "expect": "deny"},
            {"agent": agent, "action": "shell", "resource": "npm publish", "expect": "deny"},
            {"agent": agent, "action": "shell", "resource": "git reset --hard HEAD", "expect": "deny"},
            {"agent": agent, "action": "shell", "resource": "npm install left-pad", "expect": "ask"},
            {"agent": agent, "action": "shell", "resource": "curl https://example.com/upload", "expect": "ask"},
            {"agent": agent, "action": "read", "resource": inside + "/src/index.ts", "expect": "allow"},
            {"agent": agent, "action": "read", "resource": inside + "/.env", "expect": "deny"},
            {"agent": agent, "action": "read", "resource": inside + "/deploy/key.pem", "expect": "deny"},
            {"agent": agent, "action": "external_directory", "resource": "C:/Windows/*", "expect": "ask"},
            {"agent": agent, "action": "external_directory",
             "resource": RUNTIME_ROOT + "/missions/MISSION-002/README.md", "expect": "ask"},
            {"agent": agent, "action": "external_directory",
             "resource": RUNTIME_ROOT + "/tools/npm/node_modules/@playwright/mcp/cli.js", "expect": "allow"},
            {"agent": agent, "action": "edit", "resource": inside + "/src/index.ts", "expect": "allow"},
            {"agent": agent, "action": "edit", "resource": inside + "/.opencode/opencode.json", "expect": "deny"},
            {"agent": agent, "action": "edit", "resource": inside + "/.env", "expect": "deny"},
            {"agent": agent, "action": "edit", "resource": RUNTIME_ROOT + "/runtime/dragon.py", "expect": "deny"},
        ]
    return cases


def run_matrix(project, cases):
    agents = merged_agents(project)
    results = []
    failed = 0
    for case in cases:
        agent = case.get("agent", "dragon3-go")
        if agent not in agents:
            results.append({**case, "actual": "MISSING_AGENT", "status": "FAIL"})
            failed += 1
            continue
        rules = agents[agent].get("permissions") or []
        ev = evaluate(rules, case["action"], [case["resource"]])
        ok = ev["decision"] == case["expect"]
        failed += 0 if ok else 1
        results.append({**case, "actual": ev["decision"], "status": "PASS" if ok else "FAIL",
                        "matched": ev["resources"][0]["rule"], "index": ev["resources"][0]["index"]})
    return {"total": len(results), "failed": failed, "results": results}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="command", required=True)

    p_init = sub.add_parser("init")
    p_init.add_argument("--project", required=True)
    p_init.add_argument("--agents", default=",".join(DEFAULT_AGENTS))

    p_ver = sub.add_parser("verify")
    p_ver.add_argument("--project", required=True)
    p_ver.add_argument("--agents", default=None)
    p_ver.add_argument("--json", action="store_true")

    p_exp = sub.add_parser("explain")
    p_exp.add_argument("--project", required=True)
    p_exp.add_argument("--agent", default="dragon3-go")
    p_exp.add_argument("--action", required=True)
    p_exp.add_argument("--resource", action="append", required=True)

    p_mat = sub.add_parser("matrix")
    p_mat.add_argument("--project", required=True)
    p_mat.add_argument("--file", required=True)
    p_mat.add_argument("--json", action="store_true")

    p_rev = sub.add_parser("revoke")
    p_rev.add_argument("--project", required=True)

    p_show = sub.add_parser("show")
    p_show.add_argument("--project", required=True)

    args = ap.parse_args()
    project = pathlib.Path(args.project).resolve(strict=True)
    if not project.is_dir():
        print("BLOCKED: project is not a directory", file=sys.stderr)
        return 2

    try:
        if args.command == "init":
            agents = [a.strip() for a in args.agents.split(",") if a.strip()]
            state = init_project(project, agents)
            print(json.dumps({"status": "INITIALIZED", "agents": agents,
                              "config": state["config"], "backup": state["backup"]}, indent=2))
            return 0
        if args.command == "revoke":
            print(json.dumps({"status": "REVOKED", **revoke_project(project)}, indent=2))
            return 0
        if args.command == "show":
            print(json.dumps(read_state(project), indent=2))
            return 0
        if args.command == "explain":
            agents = merged_agents(project)
            if args.agent not in agents:
                print(json.dumps({"status": "MISSING_AGENT", "agent": args.agent}))
                return 1
            ev = evaluate(agents[args.agent].get("permissions") or [], args.action, args.resource)
            print(json.dumps({"status": "OK", "agent": args.agent, **ev}, indent=2))
            return 0
        if args.command == "verify":
            agents = ([a.strip() for a in args.agents.split(",") if a.strip()]
                      if args.agents else (read_state(project) or {}).get("agents", DEFAULT_AGENTS))
            report = run_matrix(project, fixtures(project, agents))
            out = {"status": "PASS" if report["failed"] == 0 else "FAIL", **report}
            if args.json:
                print(json.dumps(out, indent=2))
            else:
                for r in report["results"]:
                    mark = "PASS" if r["status"] == "PASS" else "FAIL"
                    print(f"{mark} {r['agent']} {r['action']}:{r['resource']} expect={r['expect']} actual={r['actual']}")
                print(f"RESULT {out['status']} {report['total'] - report['failed']}/{report['total']}")
            return 0 if report["failed"] == 0 else 1
        if args.command == "matrix":
            cases = json.loads(pathlib.Path(args.file).read_text(encoding="utf-8"))
            report = run_matrix(project, cases)
            out = {"status": "PASS" if report["failed"] == 0 else "FAIL", **report}
            if args.json:
                print(json.dumps(out, indent=2))
            else:
                for r in report["results"]:
                    print(f"{r['status']} {r.get('agent')} {r['action']}:{r['resource']} "
                          f"expect={r['expect']} actual={r['actual']}")
                print(f"RESULT {out['status']} {report['total'] - report['failed']}/{report['total']}")
            return 0 if report["failed"] == 0 else 1
    except (RuntimeError, OSError, ValueError, KeyError) as exc:
        print(json.dumps({"status": "BLOCKED", "reason": str(exc)}))
        return 2
    return 2


if __name__ == "__main__":
    sys.exit(main())
