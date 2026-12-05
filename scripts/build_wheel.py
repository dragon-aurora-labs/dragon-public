"""Build a deterministic pure-Python wheel for DRAGON without a build backend.

Usage: python scripts/build_wheel.py [--out dist]
The wheel bundles the CLI and the V3 runtime payload so `pip install` works offline.
"""
import argparse
import base64
import hashlib
import pathlib
import shutil
import sys
import zipfile

ROOT = pathlib.Path(__file__).resolve().parents[1]
NAME = "dragon_engineering"
VERSION = "3.0.0"
DIST_INFO = f"{NAME}-{VERSION}.dist-info"
WHEEL_NAME = f"{NAME}-{VERSION}-py3-none-any.whl"

CLI_FILES = ["dragon_cli/__init__.py", "dragon_cli/cli.py", "dragon_cli/__main__.py"]
PAYLOAD = [
    "V3/universal/dragon_universal.py",
    "V3/universal/install_adapter.py",
    "V3/universal/SHARED_STATE_SCHEMA.json",
    "V3/universal/skills/dragon3-universal/SKILL.md",
]


def payload_runtime():
    return sorted(p for p in (ROOT / "V3" / "runtime").glob("*.py")
                  if not p.name.startswith("test_"))


def payload_tree():
    rels = []
    for base in ("V3/global/agents", "V3/global/skills", "V3/addons"):
        for path in (ROOT / base).rglob("*"):
            if path.is_file() and "__pycache__" not in path.parts and path.suffix != ".pyc":
                rels.append(path.relative_to(ROOT).as_posix())
    for rel in ("V3/runtime/semgrep-utf8.ps1", "V3/runtime/checks.example.json"):
        if (ROOT / rel).is_file():
            rels.append(rel)
    return sorted(rels)


def files():
    rels = list(CLI_FILES) + list(PAYLOAD) + payload_tree()
    rels += [p.relative_to(ROOT).as_posix() for p in payload_runtime()]
    seen, unique = set(), []
    for rel in rels:
        if rel in seen:
            continue
        seen.add(rel)
        if not (ROOT / rel).is_file():
            raise SystemExit(f"missing build input: {rel}")
        unique.append(rel)
    return unique


def record_line(rel, data):
    digest = base64.urlsafe_b64encode(hashlib.sha256(data).digest()).rstrip(b"=").decode()
    return f"{rel},sha256={digest},{len(data)}"


def build(out_dir):
    out = pathlib.Path(out_dir).resolve()
    out.mkdir(parents=True, exist_ok=True)
    wheel = out / WHEEL_NAME
    rels = files()
    entries = {}
    for rel in rels:
        target = rel
        if rel.startswith("V3/"):
            target = f"dragon_cli/_payload/{rel}"
        entries[target] = (ROOT / rel).read_bytes()
    entries[f"{DIST_INFO}/METADATA"] = (
        "Metadata-Version: 2.1\n"
        f"Name: dragon-engineering\nVersion: {VERSION}\n"
        "Summary: DRAGON universal AI engineering orchestration (local CLI)\n"
        "Requires-Python: >=3.10\n"
        "License: Apache-2.0\n"
        "Description-Content-Type: text/markdown\n\n"
        "DRAGON local engineering CLI. See README.md for activation.\n").encode()
    entries[f"{DIST_INFO}/WHEEL"] = (
        "Wheel-Version: 1.0\nGenerator: dragon-build\nRoot-Is-Purelib: true\n"
        "Tag: py3-none-any\n").encode()
    entries[f"{DIST_INFO}/entry_points.txt"] = b"[console_scripts]\ndragon = dragon_cli.cli:main\n"
    record = [record_line(rel, data) for rel, data in entries.items()]
    record.append(f"{DIST_INFO}/RECORD,,")
    entries[f"{DIST_INFO}/RECORD"] = ("\n".join(record) + "\n").encode()
    tmp = wheel.with_suffix(".tmp")
    with zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as zf:
        for rel, data in entries.items():
            info = zipfile.ZipInfo(rel)
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            zf.writestr(info, data)
    tmp.replace(wheel)
    digest = hashlib.sha256(wheel.read_bytes()).hexdigest()
    (out / (WHEEL_NAME + ".sha256")).write_text(f"{digest}  {WHEEL_NAME}\n", encoding="ascii")
    print(f"wheel: {wheel}")
    print(f"bytes: {wheel.stat().st_size}")
    print(f"sha256: {digest}")
    print(f"files: {len(entries)}")
    return wheel


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(ROOT / "dist"))
    ap.add_argument("--clean", action="store_true")
    args = ap.parse_args()
    if args.clean and pathlib.Path(args.out).is_dir():
        shutil.rmtree(args.out)
    build(args.out)
