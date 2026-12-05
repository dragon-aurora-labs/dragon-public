# Configuration Reference

DRAGON resolves paths dynamically; no fixed drive or user name is required.

## Environment variables

| Variable | Purpose | Default |
|---|---|---|
| `DRAGON_ROOT` | Repository root | inferred from `V3/runtime/dragon_paths.py` or cwd parents |
| `DRAGON_V3_ROOT` | Override the `V3` directory | `<DRAGON_ROOT>/V3` |
| `DRAGON_PYTHON` | Interpreter used by installers/docs | current `sys.executable` |
| `DRAGON_GRASP_MCP` | GRASP MCP `index.js` | `V3/frameworks/grasp/mcp/dist/index.js`, then `V3/tools/...` |
| `DRAGON_TOOLS_ROOT` | Optional tools root | `V3/tools` |
| `DRAGON_SEMGREP` | Semgrep executable | `PATH` |
| `OPENCODE_CONFIG_DIR` | OpenCode config location | `~/.config/opencode` |

## Project state

- Checkpoint: `docs/dragon/checkpoint.json` (schema `dragon3-checkpoint/1`).
- Lock: `docs/dragon/checkpoint.lock` (cross-process, atomic replace).
- Adapter backups: `docs/dragon/adapter-backups/`.
- Uninstall backups: `docs/dragon/uninstall-backup-<timestamp>/`.
- State backups: `docs/dragon-backups/dragon-<timestamp>.zip`.

## CLI output

All commands accept `--json` where useful and return meaningful exit codes:

- `0` success or PASS
- `1` verification/regression failure
- `2` blocked, missing root, or invalid tool request

## Managed blocks

Adapter instructions use explicit begin/end markers. Re-running `dragon install` replaces
only the managed block and never overwrites unrelated user content.

## Provider independence

No model IDs, API keys or credentials are written by DRAGON. Each host keeps its own
authentication and permission configuration.
