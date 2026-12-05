# Platform Setup

Install adapters per project only after reviewing the dry-run:

```powershell
dragon install --project <project> --platform opencode,codex --write
dragon platforms --project <project> --json
```

## OpenCode

- Level: LIVE_VERIFIED (earlier missions).
- Native agents/skills/MCP continue to work. The universal skill is added under
  `.opencode/skills/dragon3-universal`.
- Select the approved executor/advisor models in the host; DRAGON does not change them.

## OpenAI Codex

- Level: NATIVE_LOADING_VERIFIED.
- Codex reads `AGENTS.md` and `.agents/skills/dragon3-universal`.
- Project `.codex/config.toml` is optional and may require a trusted project. Global MCP
  entries are managed separately by the user.
- Live checkpoint continuation is **not tested**.

## Google Antigravity

- Level: ADAPTER_AVAILABLE.
- Reads project `AGENTS.md`/`GEMINI.md` and `.agents/skills`.
- MCP is global/plugin-only. A snippet may be provided; it is not applied automatically.
- UI execution is **not tested**.

## Cursor

- Level: CONFIGURATION_ONLY.
- Writes `.cursor/rules/dragon.mdc` and merges `.cursor/mcp.json`.
- UI execution is **not tested**.

## Claude Code / Gemini CLI

- Level: NOT_INSTALLED in the development environment.
- `CLAUDE.md`/`.mcp.json` and `GEMINI.md`/`.gemini/settings.json` are generated as templates.
- Do not claim a live integration until the application runs it.

## Shared behavior

Host permissions and sandboxes remain authoritative. DRAGON does not port OpenCode rules to
other agents. Model credentials are never copied between providers.
