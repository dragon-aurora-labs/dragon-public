<p align="center">
  <img src="assets/dragon-banner.png" alt="DRAGON — Beyond the model. Universal AI Engineering Orchestration Framework" width="100%" />
</p>

<h1 align="center">DRAGON</h1>
<p align="center"><strong>Same models. More engineering power. Less repeated work.</strong></p>
<p align="center">A universal engineering layer for AI coding agents — memory, routing, specialized tools, independent review and evidence-based delivery.</p>

<p align="center"><strong>One engineering core. Multiple coding agents.</strong></p>

<table align="center">
  <tr>
    <td align="center" width="33%"><a href="https://opencode.ai/"><img src="assets/platforms/opencode.svg" alt="OpenCode" width="52" height="52" /></a><br/><strong>OpenCode</strong><br/><sub>Live verified</sub></td>
    <td align="center" width="33%"><a href="https://openai.com/codex/"><img src="assets/platforms/codex.svg" alt="OpenAI Codex" width="52" height="52" /></a><br/><strong>OpenAI Codex</strong><br/><sub>Native loading verified</sub></td>
    <td align="center" width="33%"><a href="https://antigravity.google/"><img src="assets/platforms/antigravity.svg" alt="Google Antigravity" width="52" height="52" /></a><br/><strong>Google Antigravity</strong><br/><sub>Adapter available</sub></td>
  </tr>
</table>

<p align="center">Shared DRAGON core · Project memory · Skills · Checkpoints · Host-specific adapters</p>
<p align="center"><sub>Choose your coding agent and keep your own model and authentication. Codex live handoff and Antigravity live execution are pending. <a href="#universal-platform-compatibility">All six adapters &amp; verification levels</a> · <a href="PLATFORM_LOGO_NOTICES.md">Logo credits</a></sub></p>

<p align="center">
  <a href="#measured-engineering-impact">Benchmarks</a> · <a href="#what-dragon-adds">Capabilities</a> · <a href="#architecture">Architecture</a> · <a href="#universal-platform-compatibility">Compatibility</a> · <a href="#daily-developer-experience">Workflow</a> · <a href="#contributing">Contribute</a>
</p>

![Status: public beta](https://img.shields.io/badge/status-public%20beta-8B5CF6?style=flat-square)
![Agents: 22](https://img.shields.io/badge/agents-22-06B6D4?style=flat-square)
![Skills: 50](https://img.shields.io/badge/skills-50-3B82F6?style=flat-square)
![Adapters: 6](https://img.shields.io/badge/adapters-6-8B5CF6?style=flat-square)
![Runtime tests: 34](https://img.shields.io/badge/runtime%20tests-34%2F34-06B6D4?style=flat-square)
![Permission fixtures: 161](https://img.shields.io/badge/permission%20fixtures-161%2F161-3B82F6?style=flat-square)

> **v3.0.0-beta.1 public beta.** DRAGON-owned code is Apache-2.0 licensed. Numerical results are internal measurements on specific fixtures, not independent certifications or promises of universal improvement. macOS, Windows 10 and live cross-agent continuation remain unverified.

## Measured engineering impact

<img src="assets/engineering-highlights.svg" width="100%" alt="24.82% lower input tokens on a 149-file fixture; 66.7% fewer file reads on a 40-file fixture; Lighthouse 47 to 99; GLB compression 87.29%; 161 of 161 permission fixtures; 34 of 34 runtime tests." />

The strongest results are in context efficiency, repeatable project recovery, tool integration, scoped verification and performance engineering. DRAGON does **not** change a foundation model's weights or intrinsic reasoning ability. It gives the model a more capable environment in which to work.

## The problem DRAGON is built to solve

DRAGON began with a broad goal: reduce as much of the practical friction developers face throughout the software engineering lifecycle as possible — requirements, architecture, implementation, debugging, security, testing, design, performance, documentation and continuity.

Modern coding agents can already perform many of these tasks. What is difficult is keeping the work consistent, selective, recoverable and verifiable across sessions, models and tools. DRAGON provides a shared engineering layer around existing agents rather than training another foundation model.

**Vision:** build value first, earn trust, grow globally. DRAGON is intended for developers worldwide; monetization is deferred until practical value and adoption are established.

## What DRAGON adds

The following is a capability comparison between an unassisted/ad hoc workflow and a configured DRAGON workflow. Other coding agents may already provide similar features; this is not a claim that stock OpenCode, Codex or any other host lacks them.

| Engineering dimension | Without the DRAGON workflow | With DRAGON | Evidence / maturity |
|---|---|---|---|
| Context retrieval | Discover relevant files again | Scoped retrieval, symbols and checkpoints | 66.7% fewer reads on M003 fixture |
| Task selection | Choose tools as needed | 18 task profiles and availability checks | Router tested; advisory |
| Model collaboration | One model may plan and judge its work | Executor + independent advisor; local visual reviewer | Live DeepSeek/GLM delegation in M002 |
| Review | Sequential or improvised review | Bounded, disjoint read-only reviewers; one writer | 2 live reviewers; 6/6 integrated tests |
| Project continuity | Reconstruct prior decisions | Shared checkpoint, stale detection, atomic writes | OpenCode resume verified; cross-agent live run pending |
| Safety | Host controls and ad hoc checks | Scoped policy, compound-command checks and host controls | 161/161 permission fixtures; not OS sandbox |
| Verification | Tests depend on the chosen workflow | Explicit gates and preserved evidence | 34 runtime tests; PASS/FAIL/BLOCKED |
| Visual work | Model-dependent visual feedback | Local screenshot/render critique, candidate comparison | Local vision verified; commercial quality unproven |
| Performance | Manual diagnosis and optimization | Browser tools, Lighthouse, 3D asset pipeline | 47 → 99 in one lab page |
| Portability | Host-specific project state | Agent-neutral runtime and six adapter templates | OpenCode live; Codex native loading; others limited |

### Where a model gains practical engineering capability

| Capability | Added mechanism | Observed result |
|---|---|---|
| Navigate a repository | Serena, GRASP, RepoWiki, local embeddings | 0.58 s GRASP analysis; 3/3 expected top-1 retrieval |
| Work with less context | Selective reads, skill selection, checkpoints | 14.34% / 24.82% lower input in two fixtures |
| Review independently | GLM-5.3 advisor and parallel reviewers | M002 advisor finding implemented; M005 6/6 tests |
| Create and inspect 3D | Blender MCP, visual critic and glTF Transform | Animated GLB playback; 87.29% compression fixture |
| Test and diagnose applications | Playwright, Chrome DevTools, Lighthouse, axe-core | Browser checks and performance evidence |
| Evaluate AI behavior | Promptfoo and local Ollama | Repeated positive/negative-control outcomes |
| Resume after interruption | Shared versioned checkpoint and guard | Stale state detected; simulated rate-limit recovery |

These are mechanisms and measured outcomes, not evidence of general model superiority.

<details>
<summary><strong>23 engineering problem areas targeted</strong></summary>

Context waste · AI cost · lost project context · repository comprehension · planning · requirements discovery · defects · security · design quality · performance · repeated work · conflicting agent edits · documentation · fragmented tooling · model dependence · platform dependence · interruption · permissions · AI evaluation · regression · manual intervention · unverifiable completion · project operations.

These are design targets, not 23 independently proven solved problems.

</details>

## Engineering profile

| Metric | Recorded value |
|---|---:|
| Development duration | ~2 months (creator-reported) |
| Personal investment | **3,500 EGP** (out-of-pocket, creator-reported) |
| Development generations | 3 (V1–V3) |
| Engineering missions | 8, plus final release closure |
| Specialized DRAGON agents | 22 |
| Skills | 50 (49 + universal skill) |
| Framework repositories reviewed | 19 |
| Components audited | 139 (M004 snapshot) |
| Native/runtime dispositions | 73 ACTIVE_NATIVE + 33 ACTIVE_RUNTIME at M004 |
| Task profiles | 18 (16 READY / 2 PARTIAL at M004; later repairs not re-counted) |
| Platform adapters | 6, with different verification levels |
| MCP integrations exercised in OpenCode | 6 distinct: Playwright, Chrome DevTools, Context7, Serena, GRASP, Blender |
| Runtime suite | 34/34 at M008; final closure ran a 2/2 subset |
| Permission fixtures | 161/161 |
| npm audit | 11 → 0 at M007 snapshot |

<img src="assets/engineering-footprint.svg" width="100%" alt="96 scoped files; 27 source files; 3,674 non-empty lines; 18 runtime modules; 7 test files; 67 documentation files; 75 separate mission Markdown reports; 278,857 bytes." />

The footprint is a local read-only measurement of `V3/runtime`, `V3/universal` and `V3/global`, excluding third-party frameworks, tools, models, caches and evidence. Non-empty lines include comments; the scan does not establish authorship of each line or the full historical repository size. The 75 mission reports were counted separately. Personal investment excludes unmeasured labor, equipment and electricity.

## Benchmarks

### 01 — Context efficiency: small repository

<img src="assets/benchmark-small.svg" width="100%" alt="Small 40-file benchmark: input 17,386 to 14,893; non-cache 19,849 to 16,816; tool calls 21 to 11; reads 15 to 5; time 44.2 to 30.5 seconds." />

| Metric | Standard | Optimized DRAGON | Reported change |
|---|---:|---:|---:|
| Input tokens | 17,386 | 14,893 | **−14.34%** |
| Output tokens | 1,889 | 1,202 | −36.37% |
| Reasoning tokens | 574 | 721 | **+25.61% worse** |
| Non-cache total | 19,849 | 16,816 | −15.28% |
| Cache read | 148,096 | 97,920 | −33.88% |
| Cache-inclusive total | 167,945 | 114,736 | −31.68% |
| Tool calls | 21 | 11 | −47.6% |
| File reads | 15 | 5 | −66.7% |
| Wall time | 44.2 s | 30.5 s | −31.07% (reported) |
| Correctness | 3/3 | 3/3 | Identical test hash |

The first optimized pilot regressed to 25,807 input tokens; the workflow was refined to avoid redundant helper reads, then B2 was measured. This is a comparison of the final optimized workflow against standard exploration, not a randomized trial.

### 02 — Context efficiency: medium repository

<img src="assets/benchmark-medium.svg" width="100%" alt="Medium 149-file benchmark: input 23,801 to 17,893; non-cache 26,855 to 20,590; reasoning 1,339 to 1,061; time 34 to 31.9 seconds; cache-inclusive total increased 20.68%." />

| Metric | Standard | Optimized DRAGON | Reported change |
|---|---:|---:|---:|
| Input tokens | 23,801 | 17,893 | **−24.82%** |
| Output tokens | 1,715 | 1,636 | −4.61% |
| Reasoning tokens | 1,339 | 1,061 | −20.76% |
| Non-cache total | 26,855 | 20,590 | **−23.33%** |
| Cache read | 103,808 | 137,088 | +32.06% |
| Cache-inclusive total | 130,663 | 157,678 | **+20.68% worse** |
| Wall time | 34.0 s | 31.9 s | −6.06% (reported) |
| Correctness | 3/3 | 3/3 | Identical test hash |

Both benchmarks used the same model and agent with standard exploration versus optimized DRAGON workflows, not stock OpenCode versus DRAGON. One task per arm; no statistically generalizable effect or actual subscription billing saving is claimed. Token accounting follows the mission reports; displayed times are rounded.

### 03 — Frontend and interactive 3D performance

<img src="assets/frontend-performance.svg" width="100%" alt="Lighthouse 47 to 99; LCP 4.1 to 0.9 seconds; TBT 4,610 to 140 ms; accessibility stays 100." />

| Metric | Before v3 | After v4 |
|---|---:|---:|
| Lighthouse mobile performance | 47 | **99** |
| LCP | 4.1 s | **0.9 s** |
| Total Blocking Time | 4,610 ms | **140 ms** |
| Accessibility | 100 | 100 |
| CLS | 0 | 0 |

A 12,978-byte WebP poster is preloaded with fetch priority; model-viewer and GLB load only after the user requests animated 3D. The animation `DRAGON_TurntableAction` has 121 animation samples, with playback time observed advancing to 1.2223 s in M007. Playwright 3/3; axe serious/critical findings 0; mobile horizontal overflow 0 px. Lab results, not real-user field measurements. This performance candidate is not a commercial design approval: visual score remained 7 / NEEDS_REVISION and the visual gate kept the baseline.

### 04 — Asset optimization and dependency security

<img src="assets/asset-security.svg" width="100%" alt="GLB 311,044 to 39,524 bytes; npm audit advisories 11 to 0." />

- **GLB:** 311,044 → 39,524 bytes (87.29% smaller), structural and animation channels checked. Later missions verified browser playback of a 3D benchmark; do not infer that the exact compressed M002 file was playback-tested.
- **npm:** 11 advisories (2 low, 5 high, 4 critical) → 0 at the M007 snapshot, through targeted changes; no blanket forced audit fix. Isolated restore: 736 packages in 49.6 s. Retest overrides for new dependency versions and untested paths.
- **Scoped security:** 161/161 permission fixtures, zero Gitleaks findings in recorded scoped scans, zero Semgrep findings/errors in the M005 21-file test, 34/34 runtime tests at M008.

### 05 — Local intelligence and continuity

<img src="assets/local-intelligence.svg" width="100%" alt="GRASP 0.58 seconds; 3/3 retrieval; 660 to 874 bytes context; 1.91 seconds incremental indexing; 18.25 seconds visual review; 768-dimensional embeddings." />

| Measurement | Result |
|---|---|
| Initial index | 46.9 s; 38-file / 47-chunk fixture |
| Incremental update | 1.91 s |
| Embeddings | 768 dimensions; local Nomic model |
| Retrieval | 3/3 expected top-1; 660–874 B returned |
| GRASP | 0.58 s; 2 layers (10 data, 17 utilities); 150 tools available, project-scoped |
| RepoWiki | 42-file zero-LLM file map; ranking not architecture truth |
| Context7 | 1.2 s / 5,034 B Playwright documentation |
| Skill selection | ~4.95 KB frontend profile vs 41.9 KB all skills (~88.2% less selected instruction bytes) |
| Local visual reviewer | 138.53 s first long run (truncated), 18.25 s compact warm run; not equivalent trials |
| Parallel reviewers | 2 read-only children, 16,754 input / 852 output tokens, 7.6 s and 12.6 s; 6/6 integrated tests |
| Checkpoint concurrency | 2 simultaneous saves → revision 2, 2 history entries, valid JSON |
| Local Promptfoo | 2 repeated runs, positive PASS / deliberate negative FAIL, 97 tokens each; harness verification |
| Recovery | Simulated rate limit → blocked + preserved checkpoint → cleared/resumed |

No parallel speedup, general retrieval accuracy, cloud billing reduction or creative quality is inferred. Local inference avoids cloud API charges for those calls, not all hardware/electricity costs.

<details>
<summary><strong>Evidence map and reproducibility</strong></summary>

| Claim | Internal record to publish after sanitization |
|---|---|
| Small benchmark | M003 / TOKEN_AB_BENCHMARK.json |
| Medium benchmark and parallel review | M005 / MEDIUM_TOKEN_BENCHMARK.json; PARALLEL_BENCHMARK.json |
| Semantic retrieval and routing | M004 / PROJECT_INTELLIGENCE_REPORT.md; COMPLETE_CAPABILITY_INVENTORY.json |
| Repairs, local evaluation and animation | M005–M006 / FINAL_ACCEPTANCE_REPORT.md |
| Performance and audit closure | M007 / FINAL_ACCEPTANCE_REPORT.md; RELEASE_MANIFEST.json |
| Universal adapters and locking | M008 / CROSS_PLATFORM_TEST_REPORT.md; PLATFORM_COMPATIBILITY_MATRIX.md |
| Final baseline | FINAL-RELEASE / FINAL_STATUS.md; RELEASE_MANIFEST.json; ACCEPTANCE.txt |

These are reported internal paths, not links to published evidence. The original reports, immutable fixtures and scripts must be sanitized and supplied before claiming public reproducibility. The accompanying [benchmark data](BENCHMARK_DATA.json) records the values used for the charts.

</details>

## Architecture

<img src="assets/architecture.svg" width="100%" alt="Six coding agent adapters connect to a shared DRAGON core with memory, routing, orchestration, planning, gates and recovery. Host permissions remain authoritative." />

<details>
<summary><strong>Detailed architecture and enforcement boundaries</strong></summary>

```mermaid
flowchart TB
  U["Developer / supported coding agent"] --> A["Adapter layer<br/>OpenCode · Codex · Antigravity · Cursor · Claude · Gemini"]
  A --> I["Project instructions + shared skill"]
  A --> C["Shared DRAGON core"]

  C --> R["Task router<br/>18 profiles · advisory"]
  C --> S["Shared state<br/>checkpoint · lock · drift"]
  C --> K["Project intelligence<br/>checkpoint · Serena · RepoWiki · GRASP · nomic"]
  C --> M["Model orchestration<br/>executor · advisor · local vision"]
  C --> P["Parallel planner<br/>dependencies · ownership · bounds"]
  C --> Q["Quality & security gates"]
  C --> V["Visual critic + candidate gate"]
  C --> O["Automation outbox<br/>Plane / n8n"]
  C --> E["Evidence + recovery"]

  H["Host permissions, sandbox and approvals"] -. "authoritative" .-> A
  R -. "recommends, does not grant" .-> H
  Q --> D["Verified delivery"]
  V --> D
  E --> D
```

**Advisory vs enforced:** the router, skill guidance and checkpoint instructions are
advisory. Host permissions, sandboxes, and the OpenCode permission rules are the enforcement
layer. DRAGON never treats a routing decision as permission to bypass a host control.

</details>

## Multi-model intelligence

The verified OpenCode architecture deliberately separates roles:

| Role | Model | Responsibility |
|---|---|---|
| Primary executor | **DeepSeek V4.1 Flash** | implementation, tools, tests, orchestration |
| Reasoning advisor | **GLM-5.3** | architecture, difficult debugging, independent review |
| Local visual intelligence | **Qwen3.5 9B** | screenshot/render critique; advisory only |
| Local embeddings | **Nomic Embed** | project semantic retrieval, 768 dimensions |

The advisor is read-only, has a bounded step count and cannot launch subagents. The parent
received and acted on a real advisor finding (compound-command bypass) in MISSION-002. A
bounded live parallel review in MISSION-005 ran two DeepSeek reviewers concurrently on
disjoint files; the parent integrated sequentially with 6/6 tests.

Other platforms keep **their own** authorized models, authentication and permission systems.
DRAGON does not move API keys between providers, change a host model, or claim to alter the
internal intelligence of a foundation model.

## Capability ecosystem

### Repository intelligence

- **Serena** — project-scoped semantic symbols and references; verified with `add`,
  `Greeter` and a `Greeter/greet` reference.
- **GRASP** — 150-tool architecture/dependency MCP; a 42-file analysis returned two layers
  in 0.58 s. Opt-in per project because of schema overhead.
- **RepoWiki** — zero-LLM dependency-ranked file map; useful as a map, not architecture truth.
- **Context7** — selective current library documentation; Playwright trace guidance returned
  in 1.2 s / 5,034 bytes.
- **Nomic embeddings** — 768-d local index; 3/3 expected top-1 results, 660–874 bytes of
  retrieved context, 1.91 s incremental update in the fixture.

### Software engineering

- 22 specialized agents and 50 skills, loaded selectively.
- 18 task profiles across research, discovery, architecture, frontend, backend, full-stack,
  mobile, AI, CV, data, automation, 3D, motion, security, performance, testing, deployment
  and documentation.
- OpenSpec is installed and was exercised in an isolated project (4/4 artifacts valid).
- BMAD/Superpowers and other references remain reference-only; their concepts are represented
  without installing duplicate agent hierarchies.
- Dependency- and ownership-aware parallel planning; live read-only reviewers; one writer.

### Creative intelligence

- Blender 4.5.17 + MCP 2.5.0 (isolated), Safe Mode.
- Local Qwen screenshot/render critique; advisory only.
- Visual candidate gate rejects a newer lower score.
- glTF Transform optimization; structural and animation validation.
- Browser-based animated GLB playback verified (`currentTime` advanced, 121 samples).
- Poster-first, on-demand 3D loading for performance.

### Quality engineering

Playwright, Chrome DevTools, Lighthouse, axe-core, Promptfoo, unit/integration tests and
the DRAGON evidence gate. Promptfoo was verified with a bounded local-model positive/negative-control fixture, not a general AI-quality benchmark. Current outputs are command-based PASS/FAIL/BLOCKED, not a claim of
comprehensive certification.

### Security

Gitleaks, Trivy, Semgrep, npm audit and scoped permissions. The permission model denies
tested destructive/publish/secret/runtime edits, checks compound commands, and preserves host
controls. It is a policy layer, **not an OS sandbox**.

### Project operations

Checkpoint/resume, stale-file detection, atomic locked writes, cross-session recovery,
simulated rate-limit stop state, and a local Plane/n8n outbox. Plane was inventoried as recoverable on demand; n8n has retained container/image/volume data but its Compose file is missing. Live integration is untested; the local outbox was verified without network transmission.

### Framework inventory

<details>
<summary><strong>19 reviewed framework repositories — actual dispositions</strong></summary>

| Framework | Skills | Disposition |
|---|---:|---|
| BMAD | 57 | REFERENCE_ONLY — templates; duplicate hierarchy avoided |
| Superpowers | 15 | REFERENCE_ONLY — parallel/TDD concepts already represented |
| OpenSpec | 32 | ACTIVE_RUNTIME — CLI exercised; opt-in per project |
| spec-kit | 2 | REFERENCE_ONLY — fixture only |
| Anthropic skills | 20 | REFERENCE_ONLY — no license file in checkout |
| Impeccable | 27 | REFERENCE_ONLY — creative reference |
| Taste | 1 | REFERENCE_ONLY — aesthetic reference |
| UI UX Pro Max | 13 | REFERENCE_ONLY — overlaps product UX |
| Matt Pocock | 40 | REFERENCE_ONLY — selective TypeScript reference |
| Three.js skills | 28 | REFERENCE_ONLY — no runtime package |
| R3F skills | 7 | REFERENCE_ONLY — no runtime package |
| Vercel skills | 9 | REFERENCE_ONLY — no license file in checkout |
| Playwright CLI | 2 | REFERENCE_ONLY — installed runtime is active |
| Playwright MCP | 0 | REFERENCE_ONLY — installed MCP is active |
| Chrome DevTools | 8 | REFERENCE_ONLY — installed MCP is active |
| Context7 | 10 | REFERENCE_ONLY — installed MCP is active |
| Serena | 0 | PROJECT_SCOPED runtime |
| Blender MCP | 0 | Runtime 2.5.0 isolated; repo reference |
| Promptfoo | 17 | Runtime repaired; repo reference |

</details>

## Universal platform compatibility

| Platform | Verification level | What is verified | What is not |
|---|---|---|---|
| **OpenCode 2.4.3** | **LIVE_VERIFIED** | agents, skills, MCP, permissions, live model sessions | full VS Code GUI acceptance; real provider-limit recovery |
| **OpenAI Codex 0.172.0** | **NATIVE_LOADING_VERIFIED** | `AGENTS.md`, `.agents` skill, `multi_agent_v1`, 3 global MCP entries | live checkpoint handoff; Context7 may require login; project MCP trust path unverified |
| **Google Antigravity 1.107.0** | **ADAPTER_AVAILABLE** | project rules/skills generated; global MCP snippet | global MCP application, UI execution |
| **Cursor 3.13.21** | **CONFIGURATION_ONLY** | `.cursor/rules` + `.cursor/mcp.json` generated | UI execution |
| **Claude Code** | **CONFIGURATION_ONLY** | app absent; templates generated | install/live execution |
| **Gemini CLI** | **CONFIGURATION_ONLY** | app absent; templates generated | install/live execution |

OpenCode agent definitions and permissions are **not portable unchanged**. The universal layer
is shared state, runtime, instructions and adapters, not a promise that every host behaves
identically.

## Daily developer experience

```text
Describe objective
  → adaptive discovery
  → restore project memory
  → select relevant capabilities
  → plan and execute
  → independent review when justified
  → quality/security/visual gates
  → save evidence + checkpoint
  → deliver
```

Example prompts:

- **Full-stack:** “Build a tenant-aware booking API and admin UI. Propose scope first, then implement, test, and checkpoint.”
- **AI research:** “Design a reproducible baseline for this dataset, audit leakage, run a bounded evaluation, and save the evidence.”
- **Debugging:** “Reproduce the failing checkout test, trace the root cause, fix it, and run the suite.”
- **Premium frontend:** “Design a distinctive product page, capture a real screenshot, review it locally, and keep the stronger candidate.”
- **Continue elsewhere:** “Resume the project checkpoint, report drift and the next action, then continue the recorded task.”

OpenCode cross-session recovery is verified. Cross-agent live handoff to Codex remains untested; only native loading and the shared-state harness are verified.

## Engineering journey

<details>
<summary><strong>MISSION-001 — deterministic project memory</strong></summary>

Built a local Python/SQLite memory, evidence, approval and recovery foundation with strict
statuses and reversible configuration. Outcome: a deterministic memory/CLI baseline and
53 automated tests in the original system. Limitation: no live premium-agent handoff.
</details>

<details>
<summary><strong>MISSION-002 — DRAGON V3 system and permissions</strong></summary>

Installed 22 agents, 49 skills, 19 reference frameworks and local MCP/tool integrations;
added the permission policy, browser/quality gates and 3D pipeline. Verified 161 permission
fixtures, Playwright/axe/Lighthouse, and 87.29% GLB reduction. Limitations: no full A/B,
Promptfoo/Blender blocked at the time.
</details>

<details>
<summary><strong>MISSION-003 — measured efficiency and recovery</strong></summary>

Controlled small A/B: input −14.34%, non-cache −15.28%, reads −66.7%, correctness preserved.
Verified Serena/Chrome tools and cross-session checkpoint recovery. Limitation: one small
task; reasoner tokens increased.
</details>

<details>
<summary><strong>MISSION-004 — capability audit and routing</strong></summary>

Audited 139 components, added 18 task profiles, local 768-d embeddings and a parallel planner; GRASP activation remained pending. Verified 3/3 retrieval and ownership/cycle guards.
Limitation: router is advisory; live parallel not yet run.
</details>

<details>
<summary><strong>MISSION-005 — repairs and live parallel</strong></summary>

Repaired Promptfoo binding and Blender MCP 2.5.0; verified GRASP and RepoWiki tool use; ran a live two-reviewer benchmark
(16,754 child input tokens, 6/6 integrated tests). Medium A/B: input −24.82%, non-cache
−23.33%, cache-inclusive worse. Limitation: one run; no live Codex.
</details>

<details>
<summary><strong>MISSION-006 — infrastructure, frameworks, local AI</strong></summary>

Inventoried Docker data (82,578,505,728 bytes preserved) and Plane/n8n; executed OpenSpec 4/4; ran a
local Qwen Promptfoo eval with positive/negative controls; creative page measured 47/LCP 4.1 s.
Limitation: Plane/n8n not running, Sonar absent, visual score not accepted.
</details>

<details>
<summary><strong>MISSION-007 — security and performance closure</strong></summary>

Mapped 11 npm advisories to 0 with targeted OpenSpec/overrides; isolated `npm ci` 736 packages;
strict Blender 2.5 routing; poster-first performance **99 / LCP 0.9 s**. Limitation: overrides
need re-audit; visual score 7.
</details>

<details>
<summary><strong>MISSION-008 — universal agent compatibility</strong></summary>

Added agent-neutral checkpoint lock/atomic writes, universal CLI, shared skill and adapters
for six platforms. Codex natively loads AGENTS.md + skill + MCP; shared harness passes;
concurrent writes verified. Final suite: 34 tests. Limitation: live Codex/Antigravity/Cursor
handoff not tested.
</details>

## Repository structure

Reported development layout; the public package is not finalized.

```text
DRAGON/
├─ V3/
│  ├─ runtime/        checkpoint, router, knowledge, gates, profiler, visual, guard, ops
│  ├─ universal/      agent-neutral CLI, adapter installer, shared skill, state schema
│  ├─ global/         source agents and skills
│  ├─ frameworks/     19 reviewed reference repositories (+ isolated Blender runtime)
│  ├─ tools/          npm CLIs, security binaries, Blender
│  ├─ activation/      capability map and smoke evidence
│  └─ missions/        MISSION-002…008, FINAL-RELEASE
├─ docs/              deterministic project records
├─ tests/             original Dragon test suite
├─ scripts/           validation and browser-check helpers
└─ vendor/            pinned local utilities
```

Installed agent/global configuration lives outside the repository and is not copied into the
public skeleton. Project adapters are generated per project under `.agents`, `.codex`,
`.opencode`, `.cursor`, `.claude` or `.gemini` as appropriate.

## Daily usage and verified environments

**Verified environment:** Windows 11, PowerShell, Python 3.10/3.12, Node 24. OpenCode live sessions, Codex native loading, and Antigravity/Cursor adapter files were tested as described below.

Open the project in OpenCode, select `dragon3-go` and the approved executor, then describe the objective. Keep host permissions intact. For Codex, native project instructions and universal skill loading were verified after adapter installation; live resume is pending. Context7 may require login and project configuration may require trust. Antigravity and Cursor need live validation.

Adapter generation and resume are provided by `universal/install_adapter.py` and `universal/dragon_universal.py`. Use `python install.py` and `dragon install --platform auto`; see the installation section below for the verified commands. Windows 11 and Ubuntu CI installation were validated; macOS and Windows 10 remain unverified.

## Who DRAGON is for

| Audience | Intended benefit |
|---|---|
| Beginners | Guided engineering workflows and learning |
| Professional developers | Less repeated exploration; structured delivery |
| AI engineers | Reproducible model evaluation and orchestration |
| Researchers | Persistent experiments and evidence |
| Freelancers | Repeatable client-project workflows |
| Software teams | Coordinated reviews and verification |
| Software companies | Shared engineering practices |
| Startup founders | Resource-aware product development |

These eight audiences are intended users, not existing adoption figures.

## Honest project status

DRAGON has **not** proven:

- commercial or artistic quality;
- general superiority over other coding agents;
- actual subscription or billing savings;
- a clean-machine public installation;
- full live cross-agent handoff;
- real provider-limit recovery (only simulated);
- complete VS Code GUI acceptance;
- live Plane or n8n runtime integration;
- final credential maintenance/rotation.

It is an **engineering technical preview**. Automated visual scores are advisory. Host
permissions remain authoritative. Public license and distribution decisions are pending.

## Public release roadmap

| Phase | Objective | State |
|---|---|---|
| 01 Foundation | Build and freeze the engineering core | Internal baseline frozen |
| 02 Validation | Real-world tasks and fair stock-agent comparison | Pending |
| 03 Accessibility | Portable installation and clean-machine test | Pending |
| 04 Global release | Sanitized code, evidence, licensing and documentation | Pending |
| 05 Community | Welcome feedback and contributors | Planned |
| 06 Ecosystem | Improve based on developer needs | Planned |
| 07 Sustainability | Decide long-term funding model | Deferred |

No architecture expansion solely to increase feature counts. The goal is a global engineering ecosystem with practical, reproducible value.

## Contributing

DRAGON is intended to welcome developers worldwide once the public repository, rights review and contribution policy are ready. Contributions can include core engineering, agent orchestration, context efficiency, skills, integrations, platform support, security, benchmark replication, documentation, UX, bug reports and research.

The planned maintainer-led workflow is issue/discussion → scoped pull request → automated checks → maintainer review → accepted release. Proposed contributions should show the problem, test evidence and trade-offs; avoid new dependencies without a clear benefit. Never submit credentials, private project data or unlicensed third-party assets. Security reports will use a private disclosure channel once established. No contribution channel, public license, or public repository URL is being claimed yet.

Private staging policies: [Contributing guide](CONTRIBUTING.md) · [Code of conduct](CODE_OF_CONDUCT.md) · [Security policy](SECURITY.md) · [Governance](GOVERNANCE.md) · [Release roadmap](ROADMAP.md). Public intake and publication remain closed until explicit maintainer approval.

## Authorship, acknowledgments and licensing

**Project identity:** DRAGON. No contributor, partnership,
endorsement, star or download claims are made.

DRAGON’s original engineering includes the shared runtime, checkpoint/evidence discipline,
routing, adapters, gates and mission methodology. It builds on third-party tools and models,
including OpenCode, OpenAI Codex, Google Antigravity, Cursor, Claude Code/Gemini CLI, Playwright,
Chrome DevTools, Lighthouse, axe-core, Promptfoo, Gitleaks, Trivy, Semgrep, Blender,
glTF Transform, Serena, GRASP, RepoWiki, Ollama, Qwen, Nomic, DeepSeek and GLM, plus the 19
reviewed frameworks. Names and trademarks belong to their owners.

**License:** Apache-2.0 for DRAGON-owned code (see `LICENSE`). Third-party tools, frameworks, models and platform marks are not bundled and retain their own terms; see `NOTICE` and `PLATFORM_LOGO_NOTICES.md`.

## Installation, supported platforms and getting started

**DRAGON 3.0.0 release candidate.** Core runtime requires **Python 3.10+** and uses the
standard library only. Node/npm integrations are optional. DRAGON does not bundle a model and
does not provide free access to paid models; use the coding agent and provider account you
already have.

### One-command install (Python 3.10+)

```powershell
git clone https://github.com/dragon-aurora-labs/dragon-public.git DRAGON
cd DRAGON
python install.py
dragon doctor
```

`python install.py` writes a per-user launcher only; it does not change global configuration.
Use `--dry-run` to preview or `--uninstall` to remove it.

### Release downloads (v3.0.0-beta.1)

The published pre-release on the repository [Releases page](https://github.com/dragon-aurora-labs/dragon-public/releases)
contains the dependency-free wheel, Windows/Linux/Python installers, source archive and
SHA-256 checksums.

```powershell
python -m pip install --no-deps dragon_engineering-3.0.0-py3-none-any.whl
dragon --version
```

Linux: `bash install.sh --write` or `python install.py` (Ubuntu CI validated). Windows 10 and
macOS are **unverified**.

### Platform matrix

| Platform | Level | Evidence |
|---|---|---|
| Windows 11 + Python 3.10/3.12 | **VERIFIED** | isolated wheel + `install.ps1`, 16 commands, uninstall |
| Ubuntu (GitHub Actions) | **CI VERIFIED** | `install.sh`, wheel install, CLI smoke |
| Windows 10 | **UNVERIFIED** | no execution evidence |
| macOS | **UNVERIFIED** | no authorized runner |
| OpenCode 2.4.3 | **LIVE_VERIFIED** | prior live sessions; native config |
| OpenAI Codex 0.172.0 | **NATIVE_LOADING_VERIFIED** | AGENTS block + skill + MCP; live handoff untested |
| Antigravity 1.107.0 | **ADAPTER_AVAILABLE** | rules/skills; UI and global MCP untested |
| Cursor 3.13.21 | **CONFIGURATION_ONLY** | rules/MCP generated; UI untested |
| Claude Code / Gemini CLI | **NOT_INSTALLED** | templates only |

### Getting started flow

1. Install DRAGON and run `dragon doctor`.
2. Open a project and run `dragon install --platform auto` (preview), then add `--write`.
3. Run `dragon init` and `dragon route --task <type>`.
4. Work with your coding agent; it resumes `docs/dragon/checkpoint.json`.
5. Save only after observed tests: `dragon checkpoint save ...`.
6. Inspect with `dragon status` and `dragon verify`.

### What DRAGON provides / what your agent provides

DRAGON provides portable project memory, task routing, adapter generation, quality/security
gates, evidence discipline and local orchestration. Your coding agent provides its own model,
authentication, sandbox, approvals and optional tools. Optional integrations (Playwright,
Serena, Blender, Promptfoo, scanners, Plane/n8n) are installed separately; missing ones do not
block the lightweight core.

See [Quick Start](docs/QUICKSTART.md), [Installation](docs/INSTALLATION.md),
[Platform Setup](docs/PLATFORM_SETUP.md), [Troubleshooting](docs/TROUBLESHOOTING.md),
[Known Limitations](docs/KNOWN_LIMITATIONS.md) and
[Release Checklist](docs/RELEASE_CHECKLIST.md).

---

<p align="center"><strong>Built in Egypt. Designed for developers worldwide.</strong><br/>DRAGON · Beyond the model.</p>
