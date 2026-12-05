"""Cross-agent adapter installer.

Writes project-scoped instruction blocks, shared skills and MCP configs without
touching global configurations or credentials. Existing content is preserved;
managed blocks are replaced, JSON/TOML entries are merged only if absent.

Usage:
  python install_adapter.py --project DIR --platform codex,antigravity [--write]
"""
import argparse
import datetime
import json
import os
import pathlib
import shutil
import sys

V3 = pathlib.Path(__file__).resolve().parent.parent
NODE = os.environ.get("DRAGON_NODE") or "node"
PLAYWRIGHT = V3 / "tools/npm/node_modules/@playwright/mcp/cli.js"
CHROME = V3 / "activation/chrome-isolated.cjs"
SKILL_SOURCE = V3 / "universal/skills/dragon3-universal/SKILL.md"
START = "<!-- DRAGON:UNIVERSAL:BEGIN -->"
END = "<!-- DRAGON:UNIVERSAL:END -->"
STAMP = datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")

PLATFORMS = {
    "opencode": {"instruction": "AGENTS.md", "skill": ".opencode/skills/dragon3-universal/SKILL.md"},
    "codex": {"instruction": "AGENTS.md", "skill": ".agents/skills/dragon3-universal/SKILL.md",
              "mcp": ".codex/config.toml", "agents": ".codex/agents"},
    "antigravity": {"instruction": "AGENTS.md", "skill": ".agents/skills/dragon3-universal/SKILL.md",
                    "manifest": ".agents/skills.json", "mcp": None},
    "claude": {"instruction": "CLAUDE.md", "skill": ".claude/skills/dragon3-universal/SKILL.md",
               "mcp": ".mcp.json"},
    "gemini": {"instruction": "GEMINI.md", "skill": ".gemini/skills/dragon3-universal/SKILL.md",
               "mcp": ".gemini/settings.json"},
    "cursor": {"instruction": None, "mcp": ".cursor/mcp.json"},
}


def instruction_block(platform):
    return f"""{START}
## DRAGON universal core (managed)

This project uses the shared DRAGON runtime. Keep the host's permissions and sandbox intact.

- Resume before exploring:
  `dragon resume --project .`
- Select a minimal task profile:
  `dragon route --task <type> --project .`
- Use only the task's relevant skills/tools. Do not bulk-load all skills or run every MCP.
- Save a checkpoint after verified evidence; never store credentials or transcripts.
- If a provider limit or interruption occurs, save and stop; do not bypass limits.
- Native model/provider settings are not changed by DRAGON.
{END}
"""


def unsafe(project, rel):
    """Reject symlinked/junction paths that escape the project."""
    path = project / rel
    try:
        path.resolve().relative_to(project.resolve())
    except (ValueError, OSError):
        return True
    current = project
    for part in path.relative_to(project).parts:
        current = current / part
        if current.is_symlink() or getattr(current, "is_junction", lambda: False)():
            return True
    return False


def backup(project, rel):
    p = project / rel
    if not p.is_file():
        return None
    if unsafe(project, rel):
        raise ValueError("refusing to back up a symlinked or escaping path")
    d = project / "docs" / "dragon" / "adapter-backups" / STAMP
    d.mkdir(parents=True, exist_ok=True)
    dst = d / rel.replace("/", "__")
    shutil.copy2(p, dst)
    return str(dst)


def write_instruction(project, platform, write):
    rel = PLATFORMS[platform]["instruction"]
    if not rel:
        return []
    if unsafe(project, rel):
        return [{"file": rel, "action": "BLOCKED", "reason": "symlink/junction target"}]
    p = project / rel
    old = p.read_text(encoding="utf-8-sig") if p.is_file() else ""
    block = instruction_block(platform)
    if START in old and END in old:
        new = old[:old.index(START)] + block + old[old.index(END) + len(END):]
    else:
        new = (old.rstrip() + "\n\n" if old.strip() else "") + block
    actions = [{"file": rel, "action": "replace_block" if START in old else "append_block"}]
    if write:
        p.parent.mkdir(parents=True, exist_ok=True)
        b = backup(project, rel)
        p.write_text(new, encoding="utf-8")
        if b:
            actions[-1]["backup"] = b
    return actions


def write_skill(project, platform, write):
    rel = PLATFORMS[platform].get("skill")
    if not rel:
        return []
    if unsafe(project, rel):
        return [{"file": rel, "action": "BLOCKED", "reason": "symlink/junction target"}]
    p = project / rel
    if p.is_file():
        return [{"file": rel, "action": "exists"}]
    if write:
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(SKILL_SOURCE.read_text(encoding="utf-8"), encoding="utf-8")
    return [{"file": rel, "action": "create"}]


def mcp_servers():
    return {
        "dragon-playwright": {"command": NODE,
                              "args": [str(PLAYWRIGHT).replace("\\", "/")],
                              "env": {"PLAYWRIGHT_MCP_ISOLATED": "true",
                                      "PLAYWRIGHT_MCP_BROWSER": "chrome"}},
        "dragon-chrome-devtools": {"command": NODE,
                                   "args": [str(CHROME).replace("\\", "/")]},
        "dragon-context7": {"url": "https://mcp.context7.com/mcp"},
    }


def write_json_mcp(project, platform, write):
    rel = PLATFORMS[platform].get("mcp")
    if not rel or platform == "codex":
        return []
    if unsafe(project, rel):
        return [{"file": rel, "action": "BLOCKED", "reason": "symlink/junction target"}]
    p = project / rel
    if p.is_file():
        try:
            data = json.loads(p.read_text(encoding="utf-8-sig"))
        except ValueError as exc:
            return [{"file": rel, "action": "BLOCKED", "reason": f"existing JSON invalid: {exc}"}]
    else:
        data = {}
    servers = data.setdefault("mcpServers", {})
    added = []
    for name, cfg in mcp_servers().items():
        if name not in servers:
            servers[name] = cfg
            added.append(name)
    if write and added:
        p.parent.mkdir(parents=True, exist_ok=True)
        b = backup(project, rel)
        p.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
        return [{"file": rel, "action": "added", "servers": added, "backup": b}]
    return [{"file": rel, "action": "would_add" if added else "exists", "servers": added}]


def write_codex_toml(project, write):
    rel = ".codex/config.toml"
    if unsafe(project, rel):
        return [{"file": rel, "action": "BLOCKED", "reason": "symlink/junction target"}]
    p = project / rel
    old = p.read_text(encoding="utf-8-sig") if p.is_file() else ""
    additions = []
    for name, cfg in mcp_servers().items():
        if f"[mcp_servers.{name}]" in old:
            continue
        if "url" in cfg:
            additions.append(f'[mcp_servers.{name}]\nurl = "{cfg["url"]}"\n')
        else:
            env = cfg.get("env", {})
            lines = [f'[mcp_servers.{name}]', f'command = "{cfg["command"]}"',
                     'args = [' + ", ".join(json.dumps(a) for a in cfg["args"]) + ']']
            if env:
                lines.append(f'[mcp_servers.{name}.env]')
                lines += [f'{k} = {json.dumps(v)}' for k, v in env.items()]
            additions.append("\n".join(lines) + "\n")
    if write and additions:
        p.parent.mkdir(parents=True, exist_ok=True)
        b = backup(project, rel)
        p.write_text((old.rstrip() + "\n\n" if old.strip() else "") + "\n".join(additions), encoding="utf-8")
        return [{"file": rel, "action": "added", "servers": [a.split(".")[1].split("]")[0] for a in additions], "backup": b}]
    return [{"file": rel, "action": "would_add" if additions else "exists",
             "count": len(additions)}]


def write_codex_agents(project, write):
    d = project / ".codex" / "agents"
    agents = {
        "dragon-reviewer.toml": '''# DRAGON managed read-only reviewer
name = "dragon_reviewer"
description = "Read-only reviewer for correctness, regressions and missing tests."
developer_instructions = """
Review the requested files and report concrete findings with file/line references.
Do not edit files, run shell commands, or spawn further agents. Follow the host sandbox.
Use the project's shared DRAGON checkpoint and evidence only as input, not as approval.
"""
''',
        "dragon-security.toml": '''# DRAGON managed read-only security reviewer
name = "dragon_security"
description = "Read-only security reviewer for authorization, secrets and trust boundaries."
developer_instructions = """
Review the requested code for concrete security defects and cite file/line evidence.
Do not edit files, run shell commands, or bypass the host sandbox/permissions.
Do not print or copy credentials. Report uncertainty instead of guessing.
"""
''',
    }
    actions = []
    for name, text in agents.items():
        rel = f".codex/agents/{name}"
        if unsafe(project, rel):
            actions.append({"file": rel, "action": "BLOCKED", "reason": "symlink/junction target"})
            continue
        p = d / name
        if p.is_file():
            actions.append({"file": str(p.relative_to(project)), "action": "exists"})
        else:
            if write:
                p.parent.mkdir(parents=True, exist_ok=True)
                p.write_text(text, encoding="utf-8")
            actions.append({"file": str(p.relative_to(project)), "action": "create"})
    return actions


def write_antigravity_manifest(project, write):
    rel = ".agents/skills.json"
    if unsafe(project, rel):
        return [{"file": rel, "action": "BLOCKED", "reason": "symlink/junction target"}]
    p = project / rel
    data = {"entries": [{"path": ".agents/skills"}]}
    if p.is_file():
        try:
            existing = json.loads(p.read_text(encoding="utf-8-sig"))
            entries = existing.setdefault("entries", [])
            if not any(e.get("path") == ".agents/skills" for e in entries):
                entries.append({"path": ".agents/skills"})
            data = existing
        except ValueError:
            return [{"file": rel, "action": "BLOCKED", "reason": "existing skills.json invalid"}]
    if write:
        p.parent.mkdir(parents=True, exist_ok=True)
        b = backup(project, rel)
        p.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
        return [{"file": rel, "action": "written", "backup": b}]
    return [{"file": rel, "action": "would_write"}]


def write_cursor_rule(project, write):
    rel = ".cursor/rules/dragon.mdc"
    if unsafe(project, rel):
        return [{"file": rel, "action": "BLOCKED", "reason": "symlink/junction target"}]
    p = project / rel
    text = """---
description: DRAGON shared runtime
globs: ["**/*"]
alwaysApply: true
---
# DRAGON universal core

Resume with `dragon resume --project .`
before exploring. Use `dragon route --task` to select minimal tools. Follow host sandbox and
permission controls; do not bypass approvals. Save a checkpoint only after observed tests.
Never store credentials. If interrupted, save and stop.
"""
    if p.is_file():
        return [{"file": rel, "action": "exists"}]
    if write:
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text, encoding="utf-8")
    return [{"file": rel, "action": "create"}]


def install(project, platforms, write):
    actions = []
    for platform in platforms:
        if platform not in PLATFORMS:
            actions.append({"platform": platform, "action": "UNKNOWN"})
            continue
        actions += [{"platform": platform, **a} for a in write_instruction(project, platform, write)]
        actions += [{"platform": platform, **a} for a in write_skill(project, platform, write)]
        actions += [{"platform": platform, **a} for a in write_json_mcp(project, platform, write)]
        if platform == "codex":
            actions += [{"platform": platform, **a} for a in write_codex_toml(project, write)]
            actions += [{"platform": platform, **a} for a in write_codex_agents(project, write)]
        if platform == "antigravity":
            actions += [{"platform": platform, **a} for a in write_antigravity_manifest(project, write)]
        if platform == "cursor":
            actions += [{"platform": platform, **a} for a in write_cursor_rule(project, write)]
    return actions


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--project", required=True)
    ap.add_argument("--platform", required=True, help="comma-separated platform ids")
    ap.add_argument("--write", action="store_true")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()
    project = pathlib.Path(args.project).resolve(strict=True)
    platforms = [p.strip() for p in args.platform.split(",") if p.strip()]
    actions = install(project, platforms, args.write)
    out = {"status": "WRITTEN" if args.write else "DRY_RUN", "project": str(project),
           "platforms": platforms, "actions": actions}
    print(json.dumps(out, indent=2) if args.json else
          f"{out['status']} {len(actions)} actions for {', '.join(platforms)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

