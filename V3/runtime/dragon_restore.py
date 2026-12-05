"""Restore a DRAGON configuration backup with drift detection.

The backup directory must contain BASELINE_SHA256.json (relative, sha256, bytes)
as produced by the Mission 002 backup step. Restore refuses to overwrite files
whose current content no longer matches the baseline unless --force is given.

Usage:
  python dragon_restore.py --backup DIR --to DIR [--apply] [--force] [--json]

Without --apply it prints a plan and changes nothing.
"""
import argparse
import hashlib
import json
import pathlib
import shutil
import sys

MANIFEST = "BASELINE_SHA256.json"


def sha256(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--backup", required=True)
    ap.add_argument("--to", required=True)
    ap.add_argument("--apply", action="store_true")
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()
    backup = pathlib.Path(args.backup).resolve(strict=True)
    target = pathlib.Path(args.to).resolve(strict=True)
    manifest = backup / MANIFEST
    if not manifest.is_file():
        print(json.dumps({"status": "BLOCKED", "reason": f"missing {MANIFEST}"}))
        return 2
    rows = json.loads(manifest.read_text(encoding="utf-8-sig"))
    plan, drift, missing_backup = [], [], []
    for row in rows:
        rel = row["relative"]
        src = backup / rel
        dst = target / rel
        if not src.is_file():
            missing_backup.append(rel)
            continue
        action = "create" if not dst.exists() else "replace"
        if dst.is_file() and sha256(dst) != row["sha256"]:
            drift.append(rel)
            action = "drift"
        plan.append({"relative": rel, "action": action, "target": str(dst)})
    result = {"status": "PLAN", "backup": str(backup), "target": str(target),
              "files": len(plan), "drift": drift, "missing_in_backup": missing_backup,
              "applied": False}
    if drift and not args.force:
        result["status"] = "DRIFT_BLOCKED"
        print(json.dumps(result, indent=2) if args.json else
              f"DRIFT_BLOCKED {len(drift)} file(s) changed since baseline; pass --force to overwrite")
        return 1
    if args.apply:
        for item in plan:
            if item["action"] == "drift" and not args.force:
                continue
            src = backup / item["relative"]
            dst = target / item["relative"]
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, dst)
        result["status"] = "RESTORED"
        result["applied"] = True
    print(json.dumps(result, indent=2) if args.json else
          f"{result['status']} files={len(plan)} drift={len(drift)} applied={result['applied']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
