---
name: dragon3-autonomy
description: Initialize and verify project-scoped autonomous permissions without bypassing denies or granting unrestricted shell.
---
# Project autonomy

Use this skill when a project should run routine tests, builds, git inspection and edits without repeated prompts, while destructive and external actions stay blocked.

Runtime: `dragon doctor` or `python "$DRAGON_ROOT/V3/runtime/dragon_permissions.py"`

- `init --project <dir>` writes managed rules into `<dir>/.opencode/opencode.json` for the primary dragon3 agents. Project agent rules load after global agent rules, so they are the effective last match.
- `verify --project <dir>` evaluates 20+ positive and negative fixtures per agent against the merged rules reported by `opencode debug agents`. Require PASS.
- `explain --project <dir> --agent <id> --action shell --resource "<command>"` shows the exact winning rule.
- `revoke --project <dir>` removes only managed rules and keeps unrelated configuration.

Policy: allow read-only git, tests/builds/lint, local Playwright/Lighthouse, Gitleaks/Trivy on explicit paths, project edits, and read access to the DRAGON tool/runtime/frameworks/activation directories. Deny destructive filesystem commands, git push/reset/clean, publish/deploy, secret-file read/edit, edits to `.opencode` and DRAGON runtime, and external access outside the project except those runtime directories. Ask for dependency installs, curl/ssh/scp and unknown commands.

Do not edit `.opencode` or the permission state to grant extra access; those paths are denied for a reason. Compound commands are split and checked per segment; a denied segment denies the whole command (verified end-to-end). Build/test scripts still execute project code with the user's privileges: approval of a project means trusting its build configuration. Never claim enforcement from the matrix alone; the matrix validates resolved rules, and a live smoke test is stronger evidence.
