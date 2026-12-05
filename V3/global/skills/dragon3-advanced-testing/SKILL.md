---
name: dragon3-advanced-testing
description: Plan and run layered tests, negative cases, regressions and reproducible
  verification.
---
Map every requirement ID to tests. Establish baseline before edits. Use unit, integration, contract, E2E, property tests, mutation selectively, accessibility, visual regression, concurrency, failure injection and load in authorized isolated environment. Test real backend/database with fixtures; mock only third-party boundaries and label mocks. Cover role/tenant boundaries, duplicate requests, network loss, empty/loading/error states. Never delete, weaken, skip or bless failed tests without explicit rationale and approval. Record command, exit, duration, counts, log path, skipped cases. Use CI gates; no pass on missing evidence.
