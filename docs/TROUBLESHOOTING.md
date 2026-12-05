# Troubleshooting

| Symptom | Cause | Action |
|---|---|---|
| `DRAGON installation not found` | CLI cannot locate `V3/runtime/dragon_checkpoint.py` | Set `DRAGON_ROOT` to the checkout root, or run from inside it |
| `Python 3.10+ required` | Older interpreter | Install 3.10+ or set `DRAGON_PYTHON` |
| `dragon` not found | Launcher directory not on PATH | Add `%USERPROFILE%\.dragon\bin` or invoke `dragon.cmd` |
| `dragon init` says EXISTS | Checkpoint already present | Use `dragon status`; `--force` only with intent |
| `verify` BLOCKED, missing `next_actions` | Checkpoint saved without a next action | `dragon checkpoint save --next "..."` |
| Adapter block duplicated | Manual edit outside markers | Re-run `dragon install --write`; markers are replaced, not appended |
| Codex MCP entries missing | Project trust/config scope | Check `codex mcp list`; manage global MCP with the host |
| Context7 requires login | Provider auth | Sign in through the host only if docs are needed |
| Antigravity has no MCP | MCP is global-only | Merge the provided snippet after backing up the global file |
| `dragon uninstall` changed nothing | Dry-run default | Re-run with `--write`; inspect the printed actions |
| Checkpoint lock timeout | Another process is writing | Wait and retry; inspect `docs/dragon/checkpoint.lock` |
| `dragon tool` blocked | Script outside `V3/runtime` | Use only allowlisted runtime scripts |

## Recovery

- Checkpoints are atomic and locked; a failed write leaves the previous revision intact.
- `dragon backup` archives `docs/dragon` into `docs/dragon-backups/`.
- `dragon uninstall` backs up managed files before removal.
- If a provider limit occurs: save and stop. Do not rotate models or bypass limits.

## Not a sandbox

The permission policy is a host-level rule layer, not an OS sandbox. Do not treat it as a
security boundary for untrusted code.
