# Minimal Examples

## New project

```powershell
mkdir demo && cd demo
dragon init --objective "Build a small booking API"
dragon route --task fullstack
dragon status
```

## Resume in another agent

```powershell
dragon resume --project <project>
```

The agent receives objective, milestone, next action, test evidence and drift. It should not
scan the repository first.

## Save verified evidence

```powershell
dragon checkpoint save --project . --milestone "API tests green" --status DONE `
  --completed "Implemented /bookings" --test "pytest|PASS|12" --watch src --watch tests
dragon verify
```

## Multi-agent handoff

1. OpenCode saves the checkpoint.
2. Codex opens the same project and runs `dragon resume --project .`
3. Live Codex continuation is not yet verified; instruction/skill loading is.

## Uninstall

```powershell
dragon uninstall --dry-run
dragon uninstall --write
```
