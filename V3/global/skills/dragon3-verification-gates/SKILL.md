---
name: dragon3-verification-gates
description: Enforce test-first discipline, evidence, independent review and truthful
  release reporting.
---
Capture pre-change baseline and dirty worktree. Derive tests from acceptance IDs; where feasible reproduce failing behavior before fix. Run narrow tests first, then appropriate regression, lint/type and build checks. Inspect diff for unintended edits. For UI use actual browser checks/screenshots when available and authorized; label untested visuals. For security test only authorized scope. Independent review if high risk. Report exact command, exit/result and evidence path; distinguish executed, not run and blocked. No green claim from mock-only evidence if real behavior required. Do not delete tests or weaken gates to pass. After two repeated equivalent failures stop and revise strategy.
