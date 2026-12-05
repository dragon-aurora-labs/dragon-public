"""DRAGON project checkpoint and memory.

Stores compact, project-isolated state under <project>/docs/dragon/checkpoint.json
and a generated CHECKPOINT.md. Never writes outside the project. Refuses text that
looks like a credential. Detects stale file fingerprints before resuming.

Commands:
  save     merge a milestone update and fingerprint watched paths
  load     print the compact state (JSON with --json)
  resume   print a prompt-ready recovery block
  check    compare stored fingerprints with the current tree (exit 1 if stale)
  clear    remove the checkpoint (requires --yes)
"""
import argparse
import datetime
import hashlib
import json
import os
import pathlib
import re
import sys
import time
from contextlib import contextmanager

STATE_REL = pathlib.Path("docs") / "dragon" / "checkpoint.json"
MD_REL = pathlib.Path("docs") / "dragon" / "CHECKPOINT.md"
SECRET_PATTERNS = [
    ("openai-like key", re.compile(r"\bsk-[A-Za-z0-9_-]{20,}")),
    ("github token", re.compile(r"\bgh[pousr]_[A-Za-z0-9]{20,}")),
    ("aws key", re.compile(r"\bAKIA[0-9A-Z]{16}\b")),
    ("slack token", re.compile(r"\bxox[abprs]-[A-Za-z0-9-]{10,}")),
    ("private key", re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----")),
    ("password assignment", re.compile(r"(?i)\bpassword\s*[:=]\s*\S{6,}")),
    ("bearer token", re.compile(r"(?i)\bbearer\s+[A-Za-z0-9._-]{20,}")),
]


def utc():
    return datetime.datetime.now(datetime.timezone.utc).isoformat()


def reject_secrets(label, value):
    text = json.dumps(value) if not isinstance(value, str) else value
    for name, rx in SECRET_PATTERNS:
        if rx.search(text):
            raise ValueError(f"refusing to store {label}: looks like a {name}. Remove the secret value.")


def sha256_file(path, limit=2 * 1024 * 1024):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def fingerprint(root, rel):
    root = root.resolve()
    p = (root / rel).resolve()
    if not p.is_relative_to(root):
        raise ValueError(f"watched path escapes project: {rel}")
    if p.is_file():
        if p.stat().st_size > 2 * 1024 * 1024:
            return [{"path": rel, "skipped": "larger than 2 MiB"}]
        return [{"path": rel, "sha256": sha256_file(p), "bytes": p.stat().st_size,
                 "mtime": p.stat().st_mtime}]
    if p.is_dir():
        rows = []
        for f in sorted(p.rglob("*")):
            if not f.is_file() or any(part in (".git", "node_modules", "__pycache__", ".venv") for part in f.parts):
                continue
            if f.stat().st_size > 2 * 1024 * 1024:
                continue
            rows.append({"path": f.relative_to(root).as_posix(), "sha256": sha256_file(f),
                         "bytes": f.stat().st_size, "mtime": f.stat().st_mtime})
            if len(rows) >= 200:
                rows.append({"path": rel, "skipped": "directory truncated at 200 files"})
                break
        return rows
    return [{"path": rel, "missing": True}]


def load(project):
    p = project / STATE_REL
    if not p.is_file():
        return {"schema": "dragon3-checkpoint/1", "project": str(project), "revision": 0,
                "created_at": utc(), "updated_at": utc(), "history": []}
    return json.loads(p.read_text(encoding="utf-8-sig"))


@contextmanager
def state_lock(project, timeout=8.0):
    """Exclusive cross-process lock for shared checkpoint writes."""
    d = project / "docs" / "dragon"
    d.mkdir(parents=True, exist_ok=True)
    lock_path = d / "checkpoint.lock"
    handle = lock_path.open("a+b")
    deadline = time.monotonic() + timeout
    locked = False
    try:
        while True:
            try:
                if os.name == "nt":
                    import msvcrt
                    handle.seek(0)
                    msvcrt.locking(handle.fileno(), msvcrt.LK_NBLCK, 1)
                else:
                    import fcntl
                    fcntl.flock(handle.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
                locked = True
                break
            except OSError:
                if time.monotonic() >= deadline:
                    raise TimeoutError("checkpoint is locked by another writer")
                time.sleep(0.1)
        yield
    finally:
        if locked:
            try:
                if os.name == "nt":
                    import msvcrt
                    handle.seek(0)
                    msvcrt.locking(handle.fileno(), msvcrt.LK_UNLCK, 1)
                else:
                    import fcntl
                    fcntl.flock(handle.fileno(), fcntl.LOCK_UN)
            except OSError:
                pass
        handle.close()


def write(project, data):
    p = project / STATE_REL
    p.parent.mkdir(parents=True, exist_ok=True)
    tmp = p.with_name(p.name + ".tmp")
    tmp.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    os.replace(tmp, p)
    md = project / MD_REL
    lines = [f"# DRAGON checkpoint: {project.name}", "",
             f"Revision {data['revision']} - updated {data['updated_at']}", ""]
    for key, title in (("objective", "Objective"), ("milestone", "Milestone"), ("status", "Status")):
        if data.get(key):
            lines += [f"## {title}", "", str(data[key]), ""]
    for key, title in (("constraints", "Constraints"), ("completed", "Completed"),
                       ("blockers", "Blockers"), ("next_actions", "Next actions")):
        if data.get(key):
            lines += [f"## {title}", ""] + [f"- {x}" for x in data[key]] + [""]
    if data.get("decisions"):
        lines += ["## Decisions", ""] + [f"- {d}" for d in data["decisions"]] + [""]
    if data.get("tests"):
        lines += ["## Test evidence", ""] + [f"- {t}" for t in data["tests"]] + [""]
    md.write_text("\n".join(lines), encoding="utf-8")


def add_unique(target, values):
    for v in values or []:
        if isinstance(v, str) and v.strip() and v not in target:
            target.append(v.strip())
    return target


def _cmd_save_impl(project, args):
    data = load(project)
    for label, value in (("objective", args.objective), ("milestone", args.milestone),
                         ("status", args.status), ("note", args.note)):
        if value is not None:
            reject_secrets(label, value)
    for label, values in (("next action", args.next), ("blocker", args.blocker),
                          ("completed", args.completed), ("decision", args.decision),
                          ("constraint", args.constraint), ("test", args.test)):
        if values:
            reject_secrets(label, values)
    if args.objective is not None:
        data["objective"] = args.objective
    if args.milestone is not None:
        data["milestone"] = args.milestone
    if args.status is not None:
        data["status"] = args.status
    for key, values in (("blockers", args.blocker),
                        ("completed", args.completed), ("decisions", args.decision),
                        ("constraints", args.constraint), ("tests", args.test)):
        data.setdefault(key, [])
        add_unique(data[key], values)
    if args.next:
        data["next_actions"] = []
        add_unique(data["next_actions"], args.next)
    elif (args.status or "").upper() in {"DONE", "COMPLETE", "COMPLETED"}:
        data["next_actions"] = []
    data["revision"] = int(data.get("revision", 0)) + 1
    data["updated_at"] = utc()
    data.setdefault("history", [])
    data["history"] = (data["history"] + [{
        "revision": data["revision"], "at": data["updated_at"],
        "milestone": args.milestone, "note": args.note,
    }])[-20:]
    if args.watch:
        try:
            rows = []
            for rel in args.watch:
                rows += fingerprint(project, rel)
            data["files"] = rows
            data["fingerprinted_at"] = utc()
        except (OSError, ValueError) as exc:
            raise ValueError(f"watch failed: {exc}")
    write(project, data)
    return {"status": "SAVED", "revision": data["revision"], "path": str(project / STATE_REL)}


def cmd_save(project, args):
    with state_lock(project):
        return _cmd_save_impl(project, args)


def cmd_check(project):
    data = load(project)
    stale, missing, changed = [], [], []
    for row in data.get("files", []):
        if row.get("skipped"):
            continue
        rel = row["path"]
        p = project / rel
        if not p.is_file():
            missing.append(rel)
            continue
        if p.stat().st_size != row.get("bytes") or sha256_file(p) != row.get("sha256"):
            changed.append(rel)
    status = "CURRENT" if not (missing or changed) else "STALE"
    return {"status": status, "changed": changed, "missing": missing,
            "fingerprinted_at": data.get("fingerprinted_at")}


def cmd_resume(project):
    data = load(project)
    chk = cmd_check(project)
    lines = [f"# Resume: {project.name}", "", f"Revision {data.get('revision')} - {data.get('updated_at')}"]
    if data.get("objective"):
        lines += ["", "Objective: " + str(data["objective"])]
    if data.get("milestone"):
        lines += ["Milestone: " + str(data["milestone"])]
    if data.get("status"):
        lines += ["Status: " + str(data["status"])]
    for key, title in (("constraints", "Constraints"), ("completed", "Completed"),
                       ("blockers", "Blockers"), ("next_actions", "Next actions")):
        if data.get(key):
            lines += ["", title + ":"] + [f"- {x}" for x in data[key]]
    if data.get("decisions"):
        lines += ["", "Decisions:"] + [f"- {d}" for d in data["decisions"]]
    if data.get("tests"):
        lines += ["", "Test evidence:"] + [f"- {t}" for t in data["tests"]]
    lines += ["", f"Drift check: {chk['status']}"]
    if chk["changed"]:
        lines += ["- changed: " + ", ".join(chk["changed"][:20])]
    if chk["missing"]:
        lines += ["- missing: " + ", ".join(chk["missing"][:20])]
    lines += ["", "Verify current repository state before acting; do not assume previous approval covers new scope."]
    return "\n".join(lines)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="command", required=True)
    for name in ("save", "load", "resume", "check", "clear"):
        p = sub.add_parser(name)
        p.add_argument("--project", required=True)
        p.add_argument("--json", action="store_true")
        if name == "save":
            p.add_argument("--objective")
            p.add_argument("--milestone")
            p.add_argument("--status")
            p.add_argument("--note")
            p.add_argument("--next", action="append")
            p.add_argument("--blocker", action="append")
            p.add_argument("--completed", action="append")
            p.add_argument("--decision", action="append")
            p.add_argument("--constraint", action="append")
            p.add_argument("--test", action="append")
            p.add_argument("--watch", action="append")
        if name == "clear":
            p.add_argument("--yes", action="store_true")
    args = ap.parse_args()
    project = pathlib.Path(args.project).resolve(strict=True)
    if not project.is_dir():
        print(json.dumps({"status": "BLOCKED", "reason": "not a directory"}))
        return 2
    try:
        if args.command == "save":
            print(json.dumps(cmd_save(project, args), indent=2))
            return 0
        if args.command == "check":
            result = cmd_check(project)
            print(json.dumps(result, indent=2) if args.json else f"{result['status']} changed={len(result['changed'])} missing={len(result['missing'])}")
            return 0 if result["status"] == "CURRENT" else 1
        if args.command == "load":
            data = load(project)
            print(json.dumps(data, indent=2) if args.json else json.dumps(
                {k: data.get(k) for k in ("revision", "updated_at", "objective", "milestone", "status",
                                          "blockers", "next_actions")}, indent=2))
            return 0
        if args.command == "resume":
            print(cmd_resume(project))
            return 0
        if args.command == "clear":
            if not args.yes:
                print(json.dumps({"status": "BLOCKED", "reason": "pass --yes to clear"}))
                return 2
            for rel in (STATE_REL, MD_REL):
                p = project / rel
                if p.is_file():
                    p.unlink()
            print(json.dumps({"status": "CLEARED"}))
            return 0
    except (OSError, ValueError, KeyError) as exc:
        print(json.dumps({"status": "BLOCKED", "reason": str(exc)}))
        return 2
    return 2


if __name__ == "__main__":
    sys.exit(main())
