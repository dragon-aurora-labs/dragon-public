# Contributing to DRAGON

DRAGON is a public beta under Apache-2.0 for DRAGON-owned code. Contributions are welcome through issues and scoped pull requests. By contributing, you agree that your original contribution is licensed under the repository license; third-party material must carry compatible terms.

## How to contribute

1. Search existing issues; describe the developer problem, expected result, and a minimal reproduction using non-sensitive data.
2. Discuss scope before implementing architectural changes, adding dependencies, or changing permissions.
3. Work on a focused branch. Keep unrelated refactors and generated artifacts out of the pull request.
4. Include relevant tests, negative cases, reproducible commands, and actual results. Mark untested platforms and blocked checks honestly.
5. Submit a pull request using the template. The maintainer reviews correctness, safety, provenance, portability, and trade-offs before merge.

## Areas of interest

Shared state and recovery, context efficiency, model/agent routing, skills, integrations, platform adapters, safe execution, reproducible benchmarks, documentation, accessibility, and developer experience.

## Engineering standards

- Preserve host permission boundaries; do not bypass approval, sandbox, or provider limits.
- Keep one writer per overlapping scope; avoid cross-project memory leakage.
- For benchmark changes, record task, baseline, agent/model, version, environment, number of runs, correctness, token accounting, and both positive and negative outcomes.
- Do not change historical measurements without an attributable correction and evidence.
- Never commit credentials, private client data, proprietary prompts, or third-party assets without redistribution rights.
- Identify AI-assisted changes and upstream sources where relevant. Contributors remain accountable for submitted work.
- Do not submit third-party code or assets without compatible license and attribution.

See [governance](GOVERNANCE.md), [community standards](CODE_OF_CONDUCT.md), [security](SECURITY.md), and [roadmap](ROADMAP.md).
