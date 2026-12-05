"""Audit sensitive configuration values without printing them.

Reads a JSON file, extracts values under sensitive keys, and counts exact occurrences
in chosen directories. Output contains only key names, hashes (truncated), and file
paths/counts. The secret value never leaves the process.

Usage:
  python dragon_secret_audit.py --config <service.json> --scan <dir> [--scan <dir>...]
"""
import argparse
import hashlib
import json
import pathlib
import sys

TEXT_EXT = {".md", ".json", ".jsonc", ".txt", ".yaml", ".yml", ".py", ".js", ".cjs",
            ".mjs", ".ts", ".tsx", ".ps1", ".cmd", ".log", ".toml", ".ini", ".env", ".out"}
SENSITIVE = ("password", "passwd", "secret", "token", "api_key", "apikey", "private_key")


def collect(node, path=""):
    found = []
    if isinstance(node, dict):
        for k, v in node.items():
            key = str(k)
            if isinstance(v, str) and any(s in key.lower() for s in SENSITIVE) and len(v) >= 8:
                found.append((f"{path}.{key}" if path else key, v))
            else:
                found += collect(v, f"{path}.{key}" if path else key)
    elif isinstance(node, list):
        for i, v in enumerate(node):
            found += collect(v, f"{path}[{i}]")
    return found


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", required=True)
    ap.add_argument("--scan", action="append", required=True)
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()
    cfg = pathlib.Path(args.config)
    try:
        data = json.loads(cfg.read_text(encoding="utf-8-sig"))
    except (OSError, ValueError) as exc:
        print(json.dumps({"status": "BLOCKED", "reason": str(exc)}))
        return 2
    secrets = collect(data)
    results = []
    for key, value in secrets:
        needle = value.encode("utf-8")
        hits = []
        files = 0
        for root_arg in args.scan:
            root = pathlib.Path(root_arg)
            if not root.exists():
                continue
            candidates = [root] if root.is_file() else root.rglob("*")
            for p in candidates:
                if not p.is_file():
                    continue
                ext = p.suffix.lower()
                if ext and ext not in TEXT_EXT:
                    continue
                try:
                    if p.stat().st_size > 2 * 1024 * 1024:
                        continue
                    raw = p.read_bytes()
                except OSError:
                    continue
                files += 1
                count = raw.count(needle)
                if count:
                    hits.append({"path": str(p), "count": count})
        results.append({
            "key": key,
            "length": len(value),
            "sha256_12": hashlib.sha256(needle).hexdigest()[:12],
            "scanned_files": files,
            "matches": hits,
        })
    out = {
        "status": "OK",
        "config": str(cfg),
        "sensitive_keys": len(secrets),
        "results": results,
        "note": "No secret value is included. Any match requires review and likely rotation.",
    }
    print(json.dumps(out, indent=2) if args.json else
          f"keys={len(secrets)} " + " ".join(f"{r['key']}:{len(r['matches'])}" for r in results))
    return 0


if __name__ == "__main__":
    sys.exit(main())
