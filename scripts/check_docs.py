"""Validate relative Markdown links in README and docs (no network)."""
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
FILES = [ROOT / "README.md", *sorted((ROOT / "docs").glob("*.md")),
         *sorted((ROOT / "V3/missions/MISSION-009-DISTRIBUTION").glob("*.md")),
         *sorted((ROOT / "V3/missions/MISSION-010-FINAL-RELEASE-GATE").glob("*.md"))]
LINK = re.compile(r"\]\(([^)#]+)(?:#[^)]*)?\)")


def main():
    broken = []
    for path in FILES:
        if not path.is_file():
            continue
        text = path.read_text(encoding="utf-8", errors="ignore")
        for match in LINK.finditer(text):
            target = match.group(1).strip()
            if target.startswith(("http://", "https://", "mailto:", "#", "`")):
                continue
            if not (path.parent / target).exists():
                broken.append(f"{path.relative_to(ROOT).as_posix()}: {target}")
    for item in broken:
        print("BROKEN", item)
    print(f"checked {len(FILES)} files; broken {len(broken)}")
    return 1 if broken else 0


if __name__ == "__main__":
    sys.exit(main())
