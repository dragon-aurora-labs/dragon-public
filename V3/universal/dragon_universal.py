"""Agent-neutral DRAGON runtime entry point.

Wraps the existing checkpoint, router, knowledge and adapter installer so Codex,
Antigravity, Claude, Gemini, Cursor or OpenCode can use the same project state.

Usage:
  python dragon_universal.py status  --project DIR
  python dragon_universal.py resume  --project DIR
  python dragon_universal.py route   --task frontend --project DIR
  python dragon_universal.py knowledge query --text "..." --project DIR
  python dragon_universal.py save    --project DIR --milestone ... --status ...
  python dragon_universal.py install --platform codex,antigravity --project DIR [--write]
  python dragon_universal.py platforms
"""
import argparse
import json
import pathlib
import subprocess
import sys

V3 = pathlib.Path(__file__).resolve().parent.parent
RUNTIME = V3 / "runtime"
sys.path.insert(0, str(RUNTIME))

import dragon_checkpoint as C  # noqa: E402
import dragon_knowledge as K  # noqa: E402
import dragon_router as R  # noqa: E402
sys.path.insert(0, str(V3 / "universal"))
import install_adapter as A  # noqa: E402

REQUIRED = ("schema", "revision", "objective", "milestone", "status",
            "next_actions", "tests", "constraints", "updated_at")


def status(project):
    data = C.load(project)
    drift = C.cmd_check(project) if (project / C.STATE_REL).is_file() else {"status": "NO_CHECKPOINT"}
    return {"schema": data.get("schema"), "revision": data.get("revision"),
            "objective": data.get("objective"), "milestone": data.get("milestone"),
            "status": data.get("status"), "next_actions": data.get("next_actions", []),
            "tests": data.get("tests", []), "drift": drift,
            "checkpoint": str(project / C.STATE_REL),
            "lock": str(project / "docs/dragon/checkpoint.lock")}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("command", choices=["status", "resume", "route", "knowledge", "save",
                                        "install", "platforms", "verify"])
    ap.add_argument("--project", default=".")
    ap.add_argument("--task")
    ap.add_argument("--text")
    ap.add_argument("--platform")
    ap.add_argument("--write", action="store_true")
    ap.add_argument("--json", action="store_true")
    args, extra = ap.parse_known_args()
    project = pathlib.Path(args.project).resolve(strict=True)

    if args.command == "platforms":
        print(json.dumps(sorted(A.PLATFORMS), indent=2))
        return 0
    if args.command == "resume":
        print(C.cmd_resume(project))
        return 0
    if args.command == "status":
        print(json.dumps(status(project), indent=2, default=str))
        return 0
    if args.command == "route":
        if not args.task:
            print(json.dumps({"status": "BLOCKED", "reason": "--task required"}))
            return 2
        out = R.recommend(args.task, project, R.available())
        print(json.dumps(out, indent=2))
        return 0
    if args.command == "knowledge":
        action = extra[0] if extra else "status"
        if action == "query":
            if not args.text:
                print(json.dumps({"status": "BLOCKED", "reason": "--text required"}))
                return 2
            print(json.dumps(K.query(project, args.text, 5), indent=2))
        else:
            print(json.dumps(K.status(project), indent=2))
        return 0
    if args.command == "save":
        cmd = [sys.executable, str(RUNTIME / "dragon_checkpoint.py"), "save",
               "--project", str(project)] + extra
        return subprocess.run(cmd, shell=False).returncode
    if args.command == "install":
        platforms = (args.platform or "opencode,codex,antigravity").split(",")
        actions = A.install(project, [p.strip() for p in platforms if p.strip()], args.write)
        print(json.dumps({"status": "WRITTEN" if args.write else "DRY_RUN",
                          "project": str(project), "actions": actions}, indent=2))
        return 0
    if args.command == "verify":
        data = C.load(project)
        missing = [k for k in REQUIRED if k not in data]
        schema_ok = data.get("schema") == "dragon3-checkpoint/1"
        drift = C.cmd_check(project) if (project / C.STATE_REL).is_file() else {"status": "NO_CHECKPOINT"}
        out = {"status": "PASS" if not missing and schema_ok else "BLOCKED",
               "schema": data.get("schema"), "missing_fields": missing,
               "schema_ok": schema_ok, "drift": drift,
               "platforms": sorted(A.PLATFORMS)}
        print(json.dumps(out, indent=2))
        return 0 if out["status"] == "PASS" else 1
    return 2


if __name__ == "__main__":
    sys.exit(main())
