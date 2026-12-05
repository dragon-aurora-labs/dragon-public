"""Safe parallel task planner for DRAGON subagents.

Validates a JSON task graph before any subagent is launched:
  * unique ids, known agents, existing dependencies, no cycles;
  * parallel tasks must be read-only and own disjoint files;
  * bounded concurrency (default 3);
  * dependency batches keep integration sequential.

This tool does not spawn agents. The parent agent launches only the approved batch
through OpenCode's native subagent tool.

Usage:
  python dragon_parallel.py plan --file tasks.json [--max 3] [--json]
"""
import argparse
import json
import pathlib
import shutil
import subprocess
import sys
from collections import defaultdict

V3 = pathlib.Path(__file__).resolve().parent.parent


def known_agents():
    exe = shutil.which("opencode")
    if not exe:
        return set()
    try:
        r = subprocess.run([exe, "debug", "agents"], capture_output=True, text=True,
                           encoding="utf-8", errors="replace", timeout=120, shell=False)
        if r.returncode == 0:
            return {a["id"] for a in json.loads(r.stdout)}
    except (OSError, ValueError, subprocess.TimeoutExpired):
        pass
    return set()


def plan(tasks, max_parallel):
    errors = []
    ids = {}
    for t in tasks:
        tid = t.get("id")
        if not tid or not isinstance(tid, str) or tid in ids:
            errors.append(f"invalid or duplicate id: {tid}")
            continue
        ids[tid] = t
    agents = known_agents()
    for t in tasks:
        aid = t.get("agent")
        if aid and agents and aid not in agents:
            errors.append(f"{t.get('id')}: unknown agent {aid}")
        for dep in t.get("depends_on", []):
            if dep not in ids:
                errors.append(f"{t.get('id')}: unknown dependency {dep}")
        if not t.get("read_only", False):
            # Writable tasks are allowed only as single-task batches.
            pass
    # cycle detection
    state = {}

    def visit(node, stack):
        if state.get(node) == 1:
            errors.append("cycle: " + " -> ".join(stack + [node]))
            return
        if state.get(node) == 2:
            return
        state[node] = 1
        for dep in ids[node].get("depends_on", []):
            visit(dep, stack + [node])
        state[node] = 2

    for tid in ids:
        visit(tid, [])

    # topological batches
    pending = {k: set(v.get("depends_on", [])) for k, v in ids.items()}
    batches = []
    done = set()
    while pending and not errors:
        ready = sorted(k for k, v in pending.items() if v <= done)
        if not ready:
            errors.append("unresolved dependency graph")
            break
        # split ready into safe parallel groups and sequential writable tasks
        parallel = []
        sequential = []
        for k in ready:
            if ids[k].get("read_only") and not ids[k].get("files"):
                parallel.append(k)
            elif ids[k].get("read_only"):
                parallel.append(k)
            else:
                sequential.append(k)
        # ownership check inside the parallel group
        owners = defaultdict(list)
        for k in parallel:
            for f in ids[k].get("files", []):
                owners[str(f)].append(k)
        conflicts = {f: os for f, os in owners.items() if len(os) > 1}
        if conflicts:
            errors.append("file ownership conflict: " + json.dumps(conflicts))
        # bound concurrency
        group = parallel[:max_parallel]
        rest = parallel[max_parallel:]
        if group:
            batches.append({"mode": "parallel", "tasks": group})
        for k in rest:
            batches.append({"mode": "sequential", "tasks": [k]})
        for k in sequential:
            batches.append({"mode": "sequential", "tasks": [k]})
        for k in ready:
            done.add(k)
            pending.pop(k, None)
    return {"status": "PASS" if not errors else "BLOCKED", "errors": errors,
            "tasks": len(tasks), "batches": batches, "max_parallel": max_parallel,
            "note": "Planner only; parent launches approved batches via native subagent tool."}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="command", required=True)
    p = sub.add_parser("plan")
    p.add_argument("--file", required=True)
    p.add_argument("--max", type=int, default=3)
    p.add_argument("--json", action="store_true")
    args = ap.parse_args()
    try:
        tasks = json.loads(pathlib.Path(args.file).read_text(encoding="utf-8"))
        if not isinstance(tasks, list):
            raise ValueError("task file must be a JSON list")
        out = plan(tasks, max(1, min(args.max, 4)))
        print(json.dumps(out, indent=2) if args.json else
              f"{out['status']} tasks={out['tasks']} batches={len(out['batches'])} errors={out['errors']}")
        return 0 if out["status"] == "PASS" else 2
    except (OSError, ValueError) as exc:
        print(json.dumps({"status": "BLOCKED", "reason": str(exc)}))
        return 2


if __name__ == "__main__":
    sys.exit(main())
