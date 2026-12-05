"""Deterministic credential-pattern scan for release candidates (no network)."""
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
TEXT = {".py", ".md", ".json", ".toml", ".ps1", ".sh", ".yml", ".yaml", ".cjs", ".js"}
SKIP_PARTS = {".git", "__pycache__", "frameworks", "tools", ".venv", "vendor", "activation",
              "missions", "dist", "build", "security-lab"}
PATTERNS = {
    "aws_access_key": re.compile(r"AKIA[0-9A-Z]{16}"),
    "github_token": re.compile(r"gh[pousr]_[A-Za-z0-9]{30,}"),
    "openai_key": re.compile(r"sk-[A-Za-z0-9]{32,}"),
    "private_key": re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----[\s\S]{40,}?-----END"),
    "generic_secret_assignment": re.compile(
        r"(?i)(?:api[_-]?key|secret|token|password)\s*[:=]\s*['\"][A-Za-z0-9_\-+/=]{24,}['\"]"),
}
# Explicit synthetic fixture used to prove checkpoint secret exclusion.
ALLOW = {pathlib.Path("V3/runtime/test_mission004.py")}


def main():
    findings = []
    for path in ROOT.rglob("*"):
        if not path.is_file() or path.suffix.lower() not in TEXT:
            continue
        rel = path.relative_to(ROOT)
        if rel in ALLOW or any(part in SKIP_PARTS for part in rel.parts):
            continue
        text = path.read_text(encoding="utf-8", errors="ignore")
        for name, pattern in PATTERNS.items():
            if pattern.search(text):
                findings.append({"file": rel.as_posix(), "rule": name})
    for item in findings:
        print(f"FINDING {item['rule']} {item['file']}")
    print(f"scanned {sum(1 for p in ROOT.rglob('*') if p.is_file() and p.suffix.lower() in TEXT)} files; findings {len(findings)}")
    return 1 if findings else 0


if __name__ == "__main__":
    sys.exit(main())
