"""Simulated provider limit guard.

Writes a project-local stop state so an agent can checkpoint and stop safely when a
provider rate limit or allowance exhaustion is simulated. This does not call or inspect
the provider and never bypasses a real limit.

Usage:
  python dragon_guard.py simulate --project DIR --mode rate_limit|exhausted
  python dragon_guard.py check    --project DIR
  python dragon_guard.py clear    --project DIR
"""
import argparse
import datetime
import json
import pathlib
import sys

STATE = pathlib.Path("docs") / "dragon" / "limits.json"


def utc():
    return datetime.datetime.now(datetime.timezone.utc).isoformat()


def load(project):
    p = project / STATE
    if not p.is_file():
        return None
    return json.loads(p.read_text(encoding="utf-8"))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="command", required=True)
    for name in ("simulate", "check", "clear"):
        p = sub.add_parser(name)
        p.add_argument("--project", required=True)
        p.add_argument("--json", action="store_true")
        if name == "simulate":
            p.add_argument("--mode", choices=["rate_limit", "exhausted"], required=True)
    args = ap.parse_args()
    project = pathlib.Path(args.project).resolve(strict=True)
    state_path = project / STATE
    try:
        if args.command == "simulate":
            ckpt = project / "docs" / "dragon" / "checkpoint.json"
            state = {
                "schema": "dragon3-limit-simulation/1",
                "simulated": True,
                "mode": args.mode,
                "status": "BLOCKED",
                "created_at": utc(),
                "checkpoint_present": ckpt.is_file(),
                "message": ("Simulated provider rate limit. Save the checkpoint, stop paid calls, "
                            "and resume later." if args.mode == "rate_limit" else
                            "Simulated allowance exhaustion. Save the checkpoint and stop; do not "
                            "purchase credits or switch providers."),
            }
            state_path.parent.mkdir(parents=True, exist_ok=True)
            state_path.write_text(json.dumps(state, indent=2) + "\n", encoding="utf-8")
            print(json.dumps(state, indent=2))
            return 0
        if args.command == "clear":
            if state_path.is_file():
                state_path.unlink()
            print(json.dumps({"status": "CLEARED", "path": str(state_path)}))
            return 0
        state = load(project)
        if state and state.get("status") == "BLOCKED":
            print(json.dumps({"status": "BLOCKED", **state}, indent=2))
            return 2
        print(json.dumps({"status": "OK", "simulated": False}, indent=2))
        return 0
    except (OSError, ValueError) as exc:
        print(json.dumps({"status": "ERROR", "reason": str(exc)}))
        return 1


if __name__ == "__main__":
    sys.exit(main())
