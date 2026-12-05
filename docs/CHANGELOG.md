# Changelog

## 3.0.0-beta.1 ? public beta

- Added portable `dragon` CLI, offline wheel, Windows/Linux bootstraps and docs.
- Restored 2 agents and 4 skills; total 22 agents / 50 skills.
- Eliminated 74 fixed-path references; added portable Node resolution.
- Hardened adapter install/uninstall against symlink/junction traversal.
- Expanded wheel payload to include agents, skills and adapters (141,651 bytes,
  SHA-256 `9be591...1f88`); wheel builds are byte-identical.
- Added release-gate tests, deterministic secret/docs checks and expanded CI.
- Security: Gitleaks/custom scans 0; no credentials read or transferred.
- License: Apache-2.0 proposed, **not adopted**.

## 2.x ? historical

Historical benchmark values are preserved and were not re-measured here.
