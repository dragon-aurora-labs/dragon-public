"""Local Plane/n8n outbox adapter.

Reads a project checkpoint and emits deterministic payloads for Plane issue creation
and n8n event workflows. No network call is made; the user or an approved automation
can deliver the JSON later.

Usage:
  python dragon_ops.py emit --project DIR [--write] [--json]
"""
import argparse
import datetime
import json
import pathlib
import sys

CHECKPOINT = pathlib.Path("docs") / "dragon" / "checkpoint.json"
OUTBOX = pathlib.Path("docs") / "dragon" / "ops" / "outbox"


def load(project):
    p = project / CHECKPOINT
    if not p.is_file():
        raise RuntimeError("no checkpoint; create one before emitting ops events")
    return json.loads(p.read_text(encoding="utf-8-sig"))


def build(project, data):
    milestone = data.get("milestone") or data.get("objective") or project.name
    status = data.get("status") or "UNKNOWN"
    tests = data.get("tests") or []
    next_actions = data.get("next_actions") or []
    completed = data.get("completed") or []
    revision = data.get("revision")
    description = "\n".join([
        f"## {milestone}", "",
        f"**Project:** {project.name}",
        f"**Checkpoint revision:** {revision}",
        f"**Status:** {status}", "",
        "### Objective", str(data.get("objective") or ""), "",
        "### Completed", *(f"- {x}" for x in completed), "",
        "### Test evidence", *(f"- {x}" for x in tests), "",
        "### Next actions", *(f"- {x}" for x in next_actions), "",
        "---", "Generated locally by DRAGON; no credentials or source uploaded.",
    ]).strip()
    plane = {
        "title": f"[DRAGON] {milestone}",
        "description": description,
        "priority": "medium",
        "labels": ["dragon", "checkpoint"],
        "metadata": {"project": project.name, "revision": revision, "status": status},
    }
    n8n = {
        "event": "dragon.milestone",
        "generated_at": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "project": {"name": project.name, "path": str(project)},
        "checkpoint": {"revision": revision, "milestone": milestone, "status": status,
                       "objective": data.get("objective"), "tests": tests,
                       "next_actions": next_actions},
        "delivery": "local-outbox-only",
    }
    return {"plane_issue": plane, "n8n_event": n8n}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="command", required=True)
    p = sub.add_parser("emit")
    p.add_argument("--project", required=True)
    p.add_argument("--write", action="store_true")
    p.add_argument("--json", action="store_true")
    args = ap.parse_args()
    project = pathlib.Path(args.project).resolve(strict=True)
    try:
        data = load(project)
        payloads = build(project, data)
        out = {"status": "EMITTED", "delivery": "none (local outbox)", "payloads": payloads}
        if args.write:
            d = project / OUTBOX
            d.mkdir(parents=True, exist_ok=True)
            (d / "plane-issue.json").write_text(json.dumps(payloads["plane_issue"], indent=2) + "\n", encoding="utf-8")
            (d / "n8n-event.json").write_text(json.dumps(payloads["n8n_event"], indent=2) + "\n", encoding="utf-8")
            out["files"] = {"plane": str(d / "plane-issue.json"), "n8n": str(d / "n8n-event.json")}
        print(json.dumps(out, indent=2) if args.json else
              f"EMITTED plane+n8n payloads; write={args.write}")
        return 0
    except (OSError, ValueError, RuntimeError) as exc:
        print(json.dumps({"status": "BLOCKED", "reason": str(exc)}))
        return 2


if __name__ == "__main__":
    sys.exit(main())
