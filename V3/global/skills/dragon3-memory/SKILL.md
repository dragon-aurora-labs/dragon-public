---
name: dragon3-memory
description: Maintain portable project state and handoff across coding agents.
---

# dragon3-memory

With project-write approval maintain docs/DRAGON_STATE.md (or existing equivalent): goal, branch, current task, decisions, relevant files, exact test results, blockers, next step. Inspect existing state first; verify against git and current code. Update compactly after material milestones, keep dated evidence, never store secrets or copy whole chat. Do not overwrite existing unrelated documentation.

Runtime helper (project-isolated, secret-screening, drift-aware):
`dragon checkpoint save --project <project> --objective "..." --milestone "..." --next "..." --watch src`
Then `resume` to recover a compact context block, `check` to detect changed files, and `load --json` for machine-readable state. State is written only under `<project>/docs/dragon/`. The tool refuses text that looks like a credential. Do not invent approval from stored state.
