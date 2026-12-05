"""Project-scoped knowledge index using the existing local Ollama embedding model.

Features:
  * indexes text files under one project only;
  * skips VCS, dependencies, caches, binary, and secret-like files/contents;
  * stores chunk embeddings + file hashes under <project>/docs/dragon/knowledge/;
  * incremental update of changed files;
  * cosine query returns bounded snippets with provenance.

No cloud calls, no model download, no full repository dump.

Usage:
  python dragon_knowledge.py index  --project DIR [--max-files 300] [--max-chunks 400]
  python dragon_knowledge.py update --project DIR
  python dragon_knowledge.py query  --project DIR --text "..." [--top 5]
  python dragon_knowledge.py status --project DIR
"""
import argparse
import datetime
import hashlib
import json
import math
import os
import pathlib
import sys
import urllib.request

MODEL = "nomic-embed-text:latest"
ENDPOINT = "http://127.0.0.1:11434/api/embed"
INDEX_DIR = pathlib.Path("docs") / "dragon" / "knowledge"
INDEX_FILE = "index.json"
TEXT_EXT = {".md", ".txt", ".py", ".js", ".cjs", ".mjs", ".ts", ".tsx", ".jsx", ".json",
            ".yaml", ".yml", ".toml", ".ini", ".css", ".html", ".sql", ".go", ".rs",
            ".java", ".cs", ".rb", ".php", ".sh", ".ps1"}
SKIP_DIRS = {".git", "node_modules", ".venv", "venv", "__pycache__", "dist", "build",
             ".next", ".turbo", "coverage", ".idea", ".vscode", "knowledge"}
SECRET_NAMES = (".env", ".env.", ".pem", ".key", ".pfx", ".p12", "id_rsa", "id_ed25519",
                "credentials", "secrets")
SECRET_TEXT = ("sk-", "ghp_", "AKIA", "-----BEGIN", "password=", "password:",
               "api_key=", "apikey=")
MAX_FILE_BYTES = 200 * 1024


def utc():
    return datetime.datetime.now(datetime.timezone.utc).isoformat()


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def is_secret_path(p):
    name = p.name.lower()
    return any(s in name for s in SECRET_NAMES) or "secret" in name


def looks_secret(text):
    low = text.lower()
    return any(s.lower() in low for s in SECRET_TEXT)


def candidates(project, max_files):
    rows = []
    for p in sorted(project.rglob("*")):
        if len(rows) >= max_files:
            break
        if not p.is_file() or p.suffix.lower() not in TEXT_EXT:
            continue
        if any(part in SKIP_DIRS for part in p.parts):
            continue
        rel_parts = p.relative_to(project).parts
        if len(rel_parts) >= 2 and rel_parts[0] == "docs" and rel_parts[1] == "dragon":
            continue
        if is_secret_path(p):
            continue
        try:
            if p.stat().st_size > MAX_FILE_BYTES:
                continue
            raw = p.read_bytes()
            text = raw.decode("utf-8", errors="strict")
        except (OSError, UnicodeDecodeError):
            continue
        if looks_secret(text):
            continue
        rows.append((p, text))
    return rows


def chunks(text, size=70, overlap=10):
    lines = text.splitlines()
    out = []
    i = 0
    while i < len(lines):
        block = lines[i:i + size]
        if block:
            out.append((i + 1, min(i + size, len(lines)), "\n".join(block)))
        i += max(1, size - overlap)
    return out


def embed(texts):
    body = json.dumps({"model": MODEL, "input": texts}).encode()
    req = urllib.request.Request(ENDPOINT, data=body, headers={"Content-Type": "application/json"},
                                 method="POST")
    with urllib.request.urlopen(req, timeout=180) as resp:
        data = json.load(resp)
    vectors = data.get("embeddings")
    if not isinstance(vectors, list) or len(vectors) != len(texts):
        raise RuntimeError("embedding response shape mismatch")
    return vectors


def index_path(project):
    return project / INDEX_DIR / INDEX_FILE


def load_index(project):
    p = index_path(project)
    if not p.is_file():
        return {"schema": "dragon3-knowledge/1", "model": MODEL, "chunks": [], "files": {}}
    return json.loads(p.read_text(encoding="utf-8"))


def build(project, max_files, max_chunks, incremental):
    old = load_index(project) if incremental else {"chunks": [], "files": {}}
    old_hashes = ({k: v.get("sha256") for k, v in old.get("files", {}).items()}
                  if isinstance(old.get("files"), dict) else {})
    files, new_chunks, skipped = {}, [], 0
    existing = {}
    if incremental:
        for c in old.get("chunks", []):
            existing.setdefault(c["path"], []).append(c)
    for p, text in candidates(project, max_files):
        rel = p.relative_to(project).as_posix()
        digest = sha256(text.encode("utf-8"))
        if incremental and old_hashes.get(rel) == digest and rel in existing:
            files[rel] = {"sha256": digest, "chunks": len(existing[rel]), "bytes": len(text)}
            new_chunks.extend(existing[rel])
            continue
        parts = chunks(text)
        if len(new_chunks) + len(parts) > max_chunks:
            skipped += 1
            continue
        vectors = embed([c[2] for c in parts]) if parts else []
        for (start, end, body), vec in zip(parts, vectors):
            new_chunks.append({"path": rel, "start": start, "end": end, "sha256": digest,
                               "text": body, "vector": [round(float(x), 5) for x in vec]})
        files[rel] = {"sha256": digest, "chunks": len(parts), "bytes": len(text)}
    data = {"schema": "dragon3-knowledge/1", "model": MODEL, "updated_at": utc(),
            "project": str(project), "chunks": new_chunks, "files": files,
            "skipped_files": skipped, "max_files": max_files, "max_chunks": max_chunks}
    out = index_path(project)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(data, ensure_ascii=False) + "\n", encoding="utf-8")
    return data


def cosine(a, b):
    dot = sum(x * y for x, y in zip(a, b))
    na = math.sqrt(sum(x * x for x in a))
    nb = math.sqrt(sum(y * y for y in b))
    return dot / (na * nb) if na and nb else 0.0


def query(project, text, top):
    data = load_index(project)
    if not data.get("chunks"):
        raise RuntimeError("no index; run index first")
    vec = embed([text])[0]
    scored = sorted(((cosine(vec, c["vector"]), c) for c in data["chunks"]),
                    key=lambda x: x[0], reverse=True)[:top]
    return {
        "query": text,
        "model": data.get("model"),
        "updated_at": data.get("updated_at"),
        "results": [{"score": round(s, 4), "path": c["path"], "start": c["start"],
                     "end": c["end"], "snippet": c["text"][:320]} for s, c in scored],
        "context_bytes": sum(len(c["text"]) for _, c in scored),
    }


def status(project):
    data = load_index(project)
    p = index_path(project)
    files = data.get("files", {})
    return {"index": str(p), "exists": p.is_file(), "model": data.get("model"),
            "files": len(files) if isinstance(files, dict) else 0,
            "chunks": len(data.get("chunks", [])), "updated_at": data.get("updated_at"),
            "bytes": p.stat().st_size if p.is_file() else 0}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="command", required=True)
    for name in ("index", "update", "status"):
        p = sub.add_parser(name)
        p.add_argument("--project", required=True)
        p.add_argument("--json", action="store_true")
        if name in ("index", "update"):
            p.add_argument("--max-files", type=int, default=300)
            p.add_argument("--max-chunks", type=int, default=400)
    q = sub.add_parser("query")
    q.add_argument("--project", required=True)
    q.add_argument("--text", required=True)
    q.add_argument("--top", type=int, default=5)
    q.add_argument("--json", action="store_true")
    args = ap.parse_args()
    project = pathlib.Path(args.project).resolve(strict=True)
    try:
        if args.command == "status":
            out = status(project)
        elif args.command == "query":
            out = query(project, args.text, args.top)
        else:
            data = build(project, args.max_files, args.max_chunks, args.command == "update")
            out = {"status": "INDEXED", "files": len(data["files"]), "chunks": len(data["chunks"]),
                   "skipped_files": data["skipped_files"], "index": str(index_path(project))}
        print(json.dumps(out, indent=2) if args.json else json.dumps(out, indent=2))
        return 0
    except (OSError, ValueError, RuntimeError) as exc:
        print(json.dumps({"status": "BLOCKED", "reason": str(exc)}))
        return 2


if __name__ == "__main__":
    sys.exit(main())
