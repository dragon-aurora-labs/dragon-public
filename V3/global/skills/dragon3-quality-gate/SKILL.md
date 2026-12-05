---
name: dragon3-quality-gate
description: Use an evidence-based release gate and report actual command results.
---
Create docs/dragon/ acceptance IDs and approved plan. Use `dragon tool dragon.py` for local evidence (Python required). Initialize a new project record only with permission. After approving the exact scope and commands, configure checks.json using argv arrays, then run gate only on approved commands. Required checks cannot be silently removed or reclassified. Store logs outside commits if sensitive; report PASS/FAIL/BLOCKED based on actual exit codes, not the model. Include build, tests, security, performance and visual/AI as applicable; manual evidence must be labeled. Never claim ready if required checks failed or missing. Run against clean baseline and final state and cite artifacts.
