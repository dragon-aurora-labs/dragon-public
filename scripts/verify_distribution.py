"""Build the wheel twice and verify determinism plus payload completeness."""
import hashlib
import pathlib
import subprocess
import sys
import tempfile
import zipfile

ROOT = pathlib.Path(__file__).resolve().parents[1]


def build(out):
    p = subprocess.run([sys.executable, str(ROOT / "scripts/build_wheel.py"), "--out", out],
                       capture_output=True, text=True)
    if p.returncode != 0:
        raise SystemExit(p.stderr)
    return next(pathlib.Path(out).glob("*.whl"))


def main():
    with tempfile.TemporaryDirectory() as a, tempfile.TemporaryDirectory() as b:
        first, second = build(a), build(b)
        h1 = hashlib.sha256(first.read_bytes()).hexdigest()
        h2 = hashlib.sha256(second.read_bytes()).hexdigest()
        if h1 != h2:
            raise SystemExit(f"non-reproducible wheel: {h1} != {h2}")
        with zipfile.ZipFile(first) as zf:
            names = zf.namelist()
        agents = [n for n in names if n.startswith("dragon_cli/_payload/V3/global/agents/")
                  and n.endswith(".md")]
        skills = [n for n in names if n.endswith("/SKILL.md")]
        if len(agents) != 22 or len(skills) != 50:
            raise SystemExit(f"payload incomplete: agents={len(agents)} skills={len(skills)}")
        print(f"PASS wheel={first.name} bytes={first.stat().st_size} sha256={h1} "
              f"files={len(names)} agents={len(agents)} skills={len(skills)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
