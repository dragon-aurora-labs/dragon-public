"""DRAGON execution profiler.

Reads OpenCode's own session metadata and message timings. Separates:
  * wall-clock session time,
  * busy span (created to last activity),
  * summed model step time,
  * tool run time and dispatch wait,
  * token totals and cost as reported by OpenCode.

It never prints or stores transcript text. Usage limits are reported as unavailable
when the provider endpoint returns null instead of inventing a number.

Usage:
  python dragon_profile.py session [--session ID] [--json] [--out FILE]
  python dragon_profile.py stats [--days N] [--json]
"""
import argparse
import datetime
import json
import os
import pathlib
import shutil
import subprocess
import sys

OPENCODE = shutil.which("opencode")
MAX_EXPORT = 64 * 1024 * 1024


def run(argv, timeout=180):
    return subprocess.run(argv, capture_output=True, text=True, encoding="utf-8",
                          errors="replace", timeout=timeout, stdin=subprocess.DEVNULL,
                          shell=False)


def session_id(explicit=None):
    if explicit:
        return explicit
    env = os.environ.get("OPENCODE_SESSION_ID")
    if env:
        return env
    r = run([OPENCODE, "session", "list", "--format", "json"], timeout=60)
    data = json.loads(r.stdout)
    if isinstance(data, dict):
        data = data.get("data") or data.get("sessions") or []
    return data[0]["id"]


def export_session(sid):
    r = run([OPENCODE, "session", "export", sid, "--sanitize"], timeout=180)
    if r.returncode != 0:
        raise RuntimeError("session export failed: " + (r.stderr or "")[:300])
    if len(r.stdout) > MAX_EXPORT:
        raise RuntimeError("session export exceeds 64 MiB; use stats instead")
    return json.loads(r.stdout)


def messages(sid):
    r = run([OPENCODE, "api", "get", f"/api/session/{sid}/message"], timeout=120)
    if r.returncode != 0:
        return []
    data = json.loads(r.stdout)
    if isinstance(data, dict):
        data = data.get("data") or data.get("messages") or []
    return data


def ms(a, b):
    if a is None or b is None:
        return None
    return round((b - a) / 1000.0, 3)


def profile(sid):
    exp = export_session(sid)
    info = exp.get("info") or {}
    msgs = messages(sid)
    t = info.get("time") or {}
    wall = ms(t.get("created"), t.get("updated"))
    busy = ms(t.get("busy"), t.get("updated"))

    assistant = [m for m in exp.get("messages", []) if m.get("type") == "assistant"]
    step_times, first_tokens = [], []
    for m in assistant:
        tm = m.get("time") or {}
        d = ms(tm.get("created"), tm.get("completed") or tm.get("streamed"))
        if d is not None:
            step_times.append(d)
        ft = ms(tm.get("created"), tm.get("firstToken"))
        if ft is not None:
            first_tokens.append(ft)

    tools = {}
    tool_rows = []
    dispatch_wait = 0.0
    for m in msgs:
        for part in (m.get("content") or []):
            if not isinstance(part, dict) or part.get("type") != "tool":
                continue
            name = part.get("name") or "unknown"
            state = part.get("state") or {}
            tm = part.get("time") or {}
            dur = ms(tm.get("ran"), tm.get("completed"))
            wait = ms(tm.get("created"), tm.get("ran"))
            if dur:
                pass
            if wait:
                dispatch_wait += wait
            row = {"name": name, "status": state.get("status"), "run_seconds": dur, "wait_seconds": wait}
            tool_rows.append(row)
            agg = tools.setdefault(name, {"calls": 0, "completed": 0, "failed": 0, "running": 0,
                                          "run_seconds": 0.0})
            agg["calls"] += 1
            status = state.get("status")
            if status == "completed":
                agg["completed"] += 1
            elif status == "error":
                agg["failed"] += 1
            elif status == "running":
                agg["running"] += 1
            if dur:
                agg["run_seconds"] += dur

    tokens = info.get("tokens") or {}
    observed = {}
    for m in msgs:
        mm = m.get("model")
        if isinstance(mm, dict) and mm.get("id"):
            key = f"{mm.get('providerID')}/{mm.get('id')}"
            observed[key] = observed.get(key, 0) + 1
    model = info.get("model")
    if not model and observed:
        first = next(iter(observed)).split("/", 1)
        model = {"providerID": first[0], "id": first[1]} if len(first) == 2 else None
    agent = info.get("agent") or next((m.get("agent") for m in msgs if m.get("agent")), None)
    limits = None
    try:
        lr = run([OPENCODE, "api", "get", "/api/experimental/usage/limits"], timeout=30)
        if lr.returncode == 0:
            limits = json.loads(lr.stdout).get("data")
    except (ValueError, OSError):
        limits = None

    return {
        "schema": "dragon3-execution-profile/1",
        "generated_at": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "session": {
            "id": sid,
            "agent": agent,
            "model": model,
            "observed_models": observed,
            "cost_reported": info.get("cost"),
            "tokens": tokens,
        },
        "timing_seconds": {
            "wall_clock": wall,
            "busy_span": busy,
            "model_step_total": round(sum(step_times), 3),
            "model_steps": len(step_times),
            "tool_run_total": round(sum(r["run_seconds"] or 0 for r in tool_rows), 3),
            "tool_dispatch_wait_total": round(dispatch_wait, 3),
        },
        "latency_seconds": {
            "first_token_avg": round(sum(first_tokens) / len(first_tokens), 3) if first_tokens else None,
            "first_token_samples": len(first_tokens),
        },
        "tools": {
            "total_calls": len(tool_rows),
            "by_name": {k: {**v, "run_seconds": round(v["run_seconds"], 3)} for k, v in sorted(tools.items())},
            "slowest": sorted([r for r in tool_rows if r["run_seconds"] is not None],
                              key=lambda r: r["run_seconds"], reverse=True)[:10],
        },
        "usage_limits": {"available": limits is not None, "data": limits},
        "caveats": [
            "Token and cost values are what OpenCode reports; cost 0 does not prove a free request.",
            "Tool dispatch wait includes model-to-tool latency, not only permission prompts.",
            "No transcript text is read into this report.",
        ],
    }


def stats(days):
    r = run([OPENCODE, "stats", "--json", "--full", "--days", str(days)], timeout=120)
    if r.returncode != 0:
        raise RuntimeError("stats failed: " + (r.stderr or "")[:300])
    return json.loads(r.stdout)


def summary(p):
    t = p["timing_seconds"]
    tok = p["session"]["tokens"]
    model = p["session"]["model"] or {}
    print(f"session {p['session']['id']} agent={p['session']['agent']} "
          f"model={model.get('providerID')}/{model.get('id')}")
    print(f"tokens input={tok.get('input')} output={tok.get('output')} "
          f"reasoning={tok.get('reasoning')} cache_read={(tok.get('cache') or {}).get('read')} "
          f"cost_reported={p['session'].get('cost_reported')}")
    print(f"wall={t['wall_clock']}s busy={t['busy_span']}s model_steps={t['model_step_total']}s "
          f"tool_run={t['tool_run_total']}s dispatch_wait={t['tool_dispatch_wait_total']}s")
    print(f"first_token_avg={p['latency_seconds']['first_token_avg']}s tools={p['tools']['total_calls']}")
    print(f"usage_limits_available={p['usage_limits']['available']}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="command", required=True)
    ps = sub.add_parser("session")
    ps.add_argument("--session")
    ps.add_argument("--json", action="store_true")
    ps.add_argument("--out")
    pt = sub.add_parser("stats")
    pt.add_argument("--days", type=int, default=30)
    pt.add_argument("--json", action="store_true")
    args = ap.parse_args()
    try:
        if args.command == "stats":
            data = stats(args.days)
            out = data if args.json else json.dumps(
                {k: data.get(k) for k in ("range", "sessions", "subagents", "prompts", "steps", "tokens", "cost")},
                indent=2)
            print(out)
            return 0
        sid = session_id(args.session)
        p = profile(sid)
        if args.out:
            out = pathlib.Path(args.out)
            out.parent.mkdir(parents=True, exist_ok=True)
            out.write_text(json.dumps(p, indent=2) + "\n", encoding="utf-8")
        if args.json:
            print(json.dumps(p, indent=2))
        else:
            summary(p)
        return 0
    except (RuntimeError, OSError, ValueError, KeyError, IndexError) as exc:
        print(json.dumps({"status": "BLOCKED", "reason": str(exc)}))
        return 2


if __name__ == "__main__":
    sys.exit(main())
