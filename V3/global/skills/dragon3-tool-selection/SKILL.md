---
name: dragon3-tool-selection
description: Select narrowly scoped code search, browser, security and AI tools without
  installing unnecessary services.
---
Check existing project scripts and installed tools first. Use native grep/glob/read and LSP if available; consider Serena for symbol navigation, Context7 for version-specific docs, Playwright for browser tests, axe for accessibility, Semgrep/Gitleaks/OSV for security, Promptfoo/DeepEval for evaluation. Check official docs, versions, license, executable provenance, expected side effects, network exposure and resource costs before recommending installation. Prefer project-local pinned dev dependencies and a single tool per need. Ask for approval before installing or connecting external services. Never claim tools installed or invoked without evidence.

DRAGON runtime aids (use only when useful):
- `dragon_router.py recommend --task <type>` selects a minimal agent/skill/tool set and reports blocked/fallback capabilities.
- `dragon_knowledge.py query --project . --text "..."` retrieves bounded project snippets if an index exists; never index secrets.
- `dragon_parallel.py plan --file tasks.json` validates dependencies, file ownership and bounded read-only parallelism before any subagent launch.
These are planning aids; OpenCode permissions and the agent instructions remain the enforcement layer.
