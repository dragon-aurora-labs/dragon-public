"""Project-aware task router for DRAGON.

Selects a minimal set of agents, skills, tools and gates for a task type, checks
availability, and reports honest fallbacks. This is a planning/enforcement aid:
OpenCode still enforces agent/skill/MCP permissions; the router does not create
capabilities or bypass configuration.

Usage:
  python dragon_router.py tasks
  python dragon_router.py classify --text "build a premium product page"
  python dragon_router.py recommend --task frontend [--project DIR] [--json]
  python dragon_router.py check [--json]
"""
import argparse
import json
import os
import pathlib
import shutil
import subprocess
import sys

V3 = pathlib.Path(__file__).resolve().parent.parent
CONFIG = pathlib.Path(os.environ.get("OPENCODE_CONFIG_DIR", pathlib.Path.home() / ".config" / "opencode"))
REGISTRY = V3 / "activation" / "tool-registry-v1.json"

PROFILES = {
    "research": {
        "agents": ["dragon3-researcher", "dragon3-go"],
        "skills": ["dragon3-research", "dragon3-context", "dragon3-tool-selection"],
        "tools": ["context7", "serena"],
        "gates": ["source citations", "limitations"],
    },
    "discovery": {
        "agents": ["dragon3-discovery", "dragon3-workflow-critic"],
        "skills": ["dragon3-project-discovery", "dragon3-requirements-audit"],
        "tools": [],
        "gates": ["approved scope", "decision ledger"],
    },
    "architecture": {
        "agents": ["dragon3-architect", "dragon3-go-advisor", "dragon3-go"],
        "skills": ["dragon3-planning", "dragon3-spec-contract", "dragon3-memory"],
        "tools": ["serena", "repowiki"],
        "gates": ["independent review", "acceptance criteria"],
    },
    "frontend": {
        "agents": ["dragon3-studio", "dragon3-frontend", "dragon3-go"],
        "skills": ["dragon3-frontend", "dragon3-creative-direction", "dragon3-visual-validation",
                   "dragon3-visual-critic-local", "dragon3-performance-lab"],
        "tools": ["playwright_mcp", "playwright_test", "chrome_devtools", "lighthouse",
                  "axe_playwright", "visual_critic"],
        "gates": ["screenshot review", "axe", "lighthouse", "responsive"],
    },
    "backend": {
        "agents": ["dragon3-go", "dragon3-quality", "dragon3-security"],
        "skills": ["dragon3-engineering", "dragon3-advanced-testing", "dragon3-security"],
        "tools": ["serena", "semgrep"],
        "gates": ["unit/integration", "security review"],
    },
    "fullstack": {
        "agents": ["dragon3-fullstack", "dragon3-qa", "dragon3-security"],
        "skills": ["dragon3-fullstack-delivery", "dragon3-qa", "dragon3-security",
                   "dragon3-performance-lab"],
        "tools": ["playwright_mcp", "playwright_test", "chrome_devtools", "lighthouse",
                  "gitleaks", "trivy"],
        "gates": ["API tests", "UI tests", "security scan", "performance"],
    },
    "mobile": {
        "agents": ["dragon3-studio", "dragon3-frontend"],
        "skills": ["dragon3-frontend", "dragon3-product-ux", "dragon3-visual-validation"],
        "tools": ["playwright_mcp", "playwright_test", "lighthouse"],
        "gates": ["mobile viewport", "touch targets", "contrast"],
    },
    "ai": {
        "agents": ["dragon3-ai", "dragon3-scientist"],
        "skills": ["dragon3-ai-engineering-pro", "dragon3-llm-systems",
                   "dragon3-ai-evaluation", "dragon3-rag-memory"],
        "tools": ["promptfoo", "serena"],
        "gates": ["dataset split", "metrics", "regression threshold"],
    },
    "cv": {
        "agents": ["dragon3-scientist"],
        "skills": ["dragon3-computer-vision", "dragon3-ml-experiment", "dragon3-ai-evaluation"],
        "tools": ["serena"],
        "gates": ["leakage audit", "baseline", "metric report"],
    },
    "data": {
        "agents": ["dragon3-go", "dragon3-quality"],
        "skills": ["dragon3-data", "dragon3-engineering", "dragon3-advanced-testing"],
        "tools": ["serena"],
        "gates": ["migration test", "rollback plan"],
    },
    "automation": {
        "agents": ["dragon3-go", "dragon3-devops"],
        "skills": ["dragon3-devops", "dragon3-production-operations", "dragon3-workflow-design"],
        "tools": [],
        "gates": ["idempotency", "failure recovery"],
    },
    "3d": {
        "agents": ["dragon3-3d", "dragon3-studio"],
        "skills": ["dragon3-3d-production", "dragon3-creative-direction",
                   "dragon3-visual-critic-local", "dragon3-performance-lab"],
        "tools": ["blender", "gltf_transform", "playwright_mcp", "visual_critic"],
        "gates": ["GLB validation", "render review", "playback"],
    },
    "motion": {
        "agents": ["dragon3-studio", "dragon3-3d"],
        "skills": ["dragon3-creative-direction", "dragon3-3d-production", "dragon3-frontend"],
        "tools": ["playwright_mcp", "chrome_devtools", "visual_critic"],
        "gates": ["motion review", "frame timing", "reduced motion"],
    },
    "security": {
        "agents": ["dragon3-security", "dragon3-devsecops"],
        "skills": ["dragon3-security", "dragon3-devsecops", "dragon3-security-gate-automation"],
        "tools": ["gitleaks", "trivy", "semgrep", "sonar"],
        "gates": ["secret scan", "dependency/config scan", "threat review"],
    },
    "performance": {
        "agents": ["dragon3-quality", "dragon3-frontend"],
        "skills": ["dragon3-performance-lab", "dragon3-advanced-testing"],
        "tools": ["chrome_devtools", "lighthouse", "playwright_test"],
        "gates": ["baseline", "regression threshold"],
    },
    "testing": {
        "agents": ["dragon3-qa", "dragon3-quality"],
        "skills": ["dragon3-qa", "dragon3-advanced-testing", "dragon3-verification-gates"],
        "tools": ["playwright_test", "dragon_gate"],
        "gates": ["positive", "negative", "regression"],
    },
    "deployment": {
        "agents": ["dragon3-devops", "dragon3-security"],
        "skills": ["dragon3-devops", "dragon3-production-operations", "dragon3-security"],
        "tools": [],
        "gates": ["build", "security", "rollback", "explicit approval"],
    },
    "documentation": {
        "agents": ["dragon3-go", "dragon3-researcher"],
        "skills": ["dragon3-spec-contract", "dragon3-memory"],
        "tools": [],
        "gates": ["commands tested", "limitations stated"],
    },
}

KEYWORDS = {
    "research": ["research", "compare", "documentation", "source", "cite", "library"],
    "discovery": ["discover", "interview", "requirements", "scope", "persona"],
    "architecture": ["architecture", "design", "tradeoff", "system", "decision"],
    "frontend": ["frontend", "website", "ui", "ux", "landing", "design system", "dashboard"],
    "backend": ["api", "backend", "service", "database", "auth", "endpoint"],
    "fullstack": ["fullstack", "full-stack", "saas", "product", "checkout", "admin"],
    "mobile": ["mobile", "ios", "android", "responsive", "pwa"],
    "ai": ["llm", "rag", "agent", "embedding", "prompt", "evaluation"],
    "cv": ["computer vision", "detection", "segmentation", "pose", "image model"],
    "data": ["etl", "pipeline", "migration", "warehouse", "sql"],
    "automation": ["automation", "workflow", "script", "cron", "n8n"],
    "3d": ["3d", "blender", "gltf", "glb", "model", "render"],
    "motion": ["motion", "animation", "transition", "scroll"],
    "security": ["security", "vulnerability", "secret", "threat", "authz"],
    "performance": ["performance", "latency", "lighthouse", "bundle", "memory"],
    "testing": ["test", "coverage", "regression", "pytest", "playwright test"],
    "deployment": ["deploy", "release", "docker", "ci", "production"],
    "documentation": ["document", "readme", "guide", "handoff"],
}


def registry():
    if not REGISTRY.is_file():
        return {}
    try:
        return {x["name"]: pathlib.Path(x["path"]) for x in json.loads(REGISTRY.read_text(encoding="utf-8"))}
    except ValueError:
        return {}


def available():
    reg = registry()
    tools = {}
    for name, path in reg.items():
        tools[name] = path.exists()
    tools["semgrep"] = bool(shutil.which("semgrep"))
    tools["sonar"] = bool(shutil.which("sonar-scanner"))
    tools["repowiki"] = bool(shutil.which("repowiki"))
    tools["visual_critic"] = (V3 / "runtime" / "visual_critic.py").is_file()
    tools["dragon_gate"] = (V3 / "runtime" / "dragon.py").is_file()
    mcp = set()
    exe = shutil.which("opencode")
    if exe:
        try:
            r = subprocess.run([exe, "mcp", "list"], capture_output=True, text=True,
                               encoding="utf-8", errors="replace", timeout=60, shell=False)
            for line in (r.stdout or "").splitlines():
                if "connected" in line.lower():
                    name = line.replace("✓", "").replace("✔", "").strip().split()[0]
                    mcp.add(name)
        except (OSError, subprocess.TimeoutExpired):
            pass
    aliases = {"dragon-playwright": "playwright_mcp", "dragon-chrome-devtools": "chrome_devtools",
               "dragon-context7": "context7", "dragon-serena": "serena"}
    connected = {aliases.get(n, n) for n in mcp}
    skills = {}
    for base in (CONFIG / "skills", V3 / "global" / "skills", V3 / "addons"):
        if base.is_dir():
            for d in base.iterdir():
                if (d / "SKILL.md").is_file():
                    skills[d.name] = True
    agents = set()
    if exe:
        try:
            r = subprocess.run([exe, "debug", "agents"], capture_output=True, text=True,
                               encoding="utf-8", errors="replace", timeout=120, shell=False)
            if r.returncode == 0:
                agents = {a["id"] for a in json.loads(r.stdout) if a["id"].startswith("dragon3-")}
        except (OSError, ValueError, subprocess.TimeoutExpired):
            pass
    return {"tools": tools, "skills": skills, "agents": agents, "registry": reg,
            "mcp": connected}


def classify(text):
    low = text.lower()
    scores = {}
    for task, words in KEYWORDS.items():
        scores[task] = sum(1 for w in words if w in low)
    best = max(scores, key=scores.get) if scores else "backend"
    return {"task": best, "scores": {k: v for k, v in sorted(scores.items(), key=lambda x: -x[1]) if v}}


def recommend(task, project, avail):
    profile = PROFILES.get(task)
    if not profile:
        return {"status": "UNKNOWN_TASK", "task": task, "tasks": sorted(PROFILES)}
    agents = [{"id": a, "present": a in avail["agents"]} for a in profile["agents"]]
    skills = [{"id": s, "present": s in avail["skills"],
               "bytes": ((CONFIG / "skills" / s / "SKILL.md").stat().st_size
                         if (CONFIG / "skills" / s / "SKILL.md").is_file() else
                         ((V3 / "global" / "skills" / s / "SKILL.md").stat().st_size
                          if (V3 / "global" / "skills" / s / "SKILL.md").is_file() else 0))}
              for s in profile["skills"]]
    tools = []
    for t in profile["tools"]:
        present = bool(avail["tools"].get(t))
        status = "READY" if present else "UNAVAILABLE"
        if t in ("playwright_mcp", "chrome_devtools", "context7", "serena"):
            present = t in avail.get("mcp", set())
            status = "READY" if present else ("PROJECT_SCOPED" if t == "serena" else "UNAVAILABLE")
        if t == "promptfoo":
            status = "BLOCKED: libsql binding"
        if t == "sonar" and not present:
            status = "NOT_INSTALLED"
        if t == "blender" and not present:
            status = "NOT_INSTALLED_OR_OPTIONAL"
        tools.append({"id": t, "present": present, "status": status})
    missing_agents = [a["id"] for a in agents if not a["present"]]
    missing_skills = [s["id"] for s in skills if not s["present"]]
    blocked = [t["id"] for t in tools if t["status"].startswith("BLOCKED")]
    ready = not missing_agents and not missing_skills and not blocked
    fallbacks = []
    if blocked:
        fallbacks.append(f"{', '.join(blocked)} blocked; use manual/deterministic checks and state NOT TESTED")
    if "serena" in [t["id"] for t in tools] and "serena" not in avail.get("mcp", set()):
        fallbacks.append("Serena not project-scoped; use grep/glob/read or scaffold it for this project")
    if "blender" in [t["id"] for t in tools] and not avail["tools"].get("blender"):
        fallbacks.append("Blender unavailable; glTF validation/optimization still possible")
    if "sonar" in [t["id"] for t in tools] and not avail["tools"].get("sonar"):
        fallbacks.append("SonarQube not installed; use Gitleaks/Trivy/Semgrep and state the reduced scope")
    if project:
        route = {"schema": "dragon3-route/1", "task": task, "project": str(project),
                 "agents": agents, "skills": skills, "tools": tools, "gates": profile["gates"],
                 "fallbacks": fallbacks, "enforcement": "agent instruction + OpenCode selection; not a hard router"}
        out = project / "docs" / "dragon" / "route.json"
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(json.dumps(route, indent=2) + "\n", encoding="utf-8")
    return {"status": "READY" if ready else "PARTIAL", "task": task,
            "agents": agents, "skills": skills, "tools": tools,
            "gates": profile["gates"], "fallbacks": fallbacks,
            "estimated_skill_bytes": sum(s["bytes"] for s in skills),
            "enforcement": "agent instruction + OpenCode agent/skill/MCP selection; not a hard router"}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="command", required=True)
    sub.add_parser("tasks")
    c = sub.add_parser("classify"); c.add_argument("--text", required=True); c.add_argument("--json", action="store_true")
    r = sub.add_parser("recommend"); r.add_argument("--task", required=True); r.add_argument("--project"); r.add_argument("--json", action="store_true")
    k = sub.add_parser("check"); k.add_argument("--json", action="store_true")
    args = ap.parse_args()
    avail = available()
    if args.command == "tasks":
        print(json.dumps(sorted(PROFILES), indent=2))
        return 0
    if args.command == "classify":
        out = classify(args.text)
        print(json.dumps(out, indent=2) if args.json else f"{out['task']} {out['scores']}")
        return 0
    if args.command == "recommend":
        project = pathlib.Path(args.project).resolve(strict=True) if args.project else None
        out = recommend(args.task, project, avail)
        print(json.dumps(out, indent=2))
        return 0
    if args.command == "check":
        rows = []
        for task in sorted(PROFILES):
            rows.append(recommend(task, None, avail))
        out = {"status": "PASS" if all(r["status"] == "READY" for r in rows) else "PARTIAL",
               "tasks": len(rows), "ready": sum(1 for r in rows if r["status"] == "READY"),
               "partial": sum(1 for r in rows if r["status"] != "READY"),
               "rows": [{"task": r["task"], "status": r["status"],
                         "fallbacks": r["fallbacks"]} for r in rows]}
        print(json.dumps(out, indent=2))
        return 0
    return 2


if __name__ == "__main__":
    sys.exit(main())
