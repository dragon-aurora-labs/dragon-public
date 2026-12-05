---
name: dragon3-universal
description: Use in any coding agent to resume project state, select minimal tools, run quality gates, and save evidence through DRAGON's shared runtime.
---
# DRAGON universal core

Use the local runtime; do not duplicate it. This skill is portable across OpenCode, Codex,
Antigravity, Claude Code, Gemini CLI and Cursor when the host can run Python or shell.

Runtime root: `$DRAGON_ROOT/V3` (or the directory that contains this skill's repository).
Universal CLI: `dragon` (installed launcher) or `python "$DRAGON_ROOT/V3/universal/dragon_cli.py"`.

## Start a session

Run once before exploring:

```text
dragon resume --project .
```

Follow the reported next action and drift. Do not scan the whole repository first. If no
checkpoint exists, continue normally; do not invent one.

## Select tools

```text
dragon route --task <type> --project .
```

Load only the recommended skills/tools. The router is advisory; the host's permissions and
sandbox remain authoritative. Do not bypass host approvals.

## Test and save

Run the project's own tests/gates. Save only after observed evidence:

```text
dragon checkpoint save --project . --milestone "..." --status DONE --completed "..." --test "npm test|PASS|3" --watch src --watch test
```

Keep secrets out. The checkpoint is project-local and shared across agents. Do not store
credentials or whole transcripts. If a provider limit or interruption occurs, save the
checkpoint and stop; never circumvent limits.
