# Installation

DRAGON is a local, standard-library-first engineering layer. It does not bundle a model,
model server, browser or Docker service.

## Requirements

- Windows 11 verified; Windows 10, Linux and macOS are not verified installations.
- Python 3.10+ (3.12 used in testing).
- Git for a source checkout.
- Optional: Node 20+, coding agents (OpenCode, Codex, Antigravity, Cursor), local Ollama.

## Windows source checkout (verified)

```powershell
git clone <private-repository-url> DRAGON
cd DRAGON
./install.ps1 -DryRun     # plan only
./install.ps1 -Write      # per-user launcher; no PATH change
dragon doctor
```

The launcher is written to `%USERPROFILE%\.dragon\bin`. Add that directory to PATH manually
or call `%USERPROFILE%\.dragon\bin\dragon.cmd`.

## Offline wheel (verified)

```powershell
python scripts/build_wheel.py --out dist
python -m pip install --no-deps dist/dragon_engineering-3.0.0-py3-none-any.whl
dragon --version
```

The wheel contains the CLI and runtime payload. It has no Python dependencies and needs no
network access.

## Per-project activation

```powershell
cd <your-project>
dragon install --platform auto --write   # dry-run without --write
dragon init
dragon resume
```

`dragon install` writes only project-scoped files and backs up replaced files under
`docs/dragon/adapter-backups/`. Host permissions, models and credentials are untouched.

## Unverified

- Installation on a machine without Python.
- Linux/macOS execution.
- Public package download.
