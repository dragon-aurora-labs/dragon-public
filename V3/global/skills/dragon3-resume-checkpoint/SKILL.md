---
name: dragon3-resume-checkpoint
description: Persist compact decisions and resume without repeating interview questions
  or losing constraints.
---
With permission store a compact ledger and checkpoint under docs/dragon/ or existing project convention: revision, confirmed scope, unresolved blockers, deferred items, active task, changed files, evidence, next action, approved actions and scope. Keep project-specific secrets out. Before continuing compare repository state with checkpoint and reconcile drift; no automatic revert. Reopen only changed/unknown decisions. Never assume a previous approval covers expanded scope. If no write permission output a copyable checkpoint in chat.

## Exact interface (do not inspect the helper source or run --help)

Resume at the start of a continued task:

```text
dragon checkpoint resume --project .
```

Save after a verified milestone:

```text
dragon checkpoint save --project . --milestone "<milestone>" --status DONE --completed "<what changed>" --test "npm test|PASS|<count>" --watch src --watch test
```

Check drift after file changes:

```text
dragon checkpoint check --project .
```

Rules: run one helper command per shell call, never chain it with another command; do not open `dragon_checkpoint.py`, run `--help`, or re-read `docs/dragon/checkpoint.json` after a successful resume, because the resume block is the interface. Check the single checkpoint path directly; do not glob the repository to find it. Use the recorded next action to go straight to the relevant file. The helper refuses credential-like text and writes only inside the project. A previously approved scope does not authorize an expanded scope.
