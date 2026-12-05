---
name: dragon3-agent-eval
description: Benchmark coding agents and optimize quality per cost.
---

# dragon3-agent-eval

Freeze representative tasks, starting commits, model/version, tools, prompts and budget. Compare baseline vs new configuration on same isolated tasks; use multiple trials if possible. Record task success, tests, regressions, human intervention, time, tokens and cost where observed; mark missing data. Never leak reference answers into prompts. Prefer changes that improve verified success per cost; revert regressions.
