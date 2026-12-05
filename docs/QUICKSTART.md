# Quick Start

Requirements: Python 3.10+, Git. Windows 11 is the verified platform; Linux/macOS are not yet
verified for installation.

```powershell
git clone <private-repository-url> DRAGON
cd DRAGON
./install.ps1 -DryRun
./install.ps1 -Write
dragon doctor
mkdir demo; cd demo
dragon init --objective "My first project"
dragon route --task fullstack
dragon status
```

Wheel route: `python scripts/build_wheel.py --out dist` then
`python -m pip install --no-deps dist/dragon_engineering-3.0.0-py3-none-any.whl`.

No model is bundled. DRAGON works with the coding agent and provider account you already
have; it does not provide free access to paid models.
