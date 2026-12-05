# Discovery coverage (check applicability; never ask the entire list at once)
1. Purpose: problem, success metric, target users, scope/non-goals, alternatives.
2. Business: customer, pricing/payment/refunds, ownership, stakeholders, constraints, legal/privacy obligations to verify.
3. Actors: each role, permissions, onboarding, account recovery, deletion, admin powers, segregation.
4. Journeys: triggers, main path, alternate paths, input/output, entry/exit, mobile/desktop, accessibility, locale.
5. Workflow: states, transitions, guards, actors, ownership, approvals, notifications, timing, cancellation, retries, manual overrides, audit, rollback. For every state define allowed events and outcomes.
6. Features: must/should/later, dependencies, boundaries, non-goals, acceptance examples.
7. UX: brand, content, navigation, page inventory, interactions, errors/loading/empty, responsive, accessibility, visual references.
8. Domain/data: terminology, entities, identifiers, relations, invariants, lifecycle, retention, import/export, backup/recovery.
9. Architecture: interfaces, deployment topology, constraints, integration contracts, compatibility, migration, failure isolation.
10. AI: task definition, input/output, model families, evidence, data consent and split, metrics/baseline, error handling, human review, hallucination/abstention, latency/cost, privacy, compute constraints, versioning, drift and evaluation.
11. Automation: trigger, schedule, permissions, deduplication/idempotency, retries, rate limits, failure alerts, human approval, pause/stop.
12. Integrations: third-party source of truth, auth, data sharing, timeout, webhook replay, unavailable provider fallback, billing and sandbox.
13. Security: trust boundaries, threat model, authz, least privilege, secrets, logging, abuse, multi-tenant isolation, approved test scope.
14. Operations: budget, target environment, scale, SLO, observability, incident response, backups, maintenance, ownership, rollback.
15. Quality: acceptance criteria by actor/workflow, negative tests, regression, performance and accessibility budgets, release blockers.
16. Delivery: milestones, dependencies, versioned spec approval, rollout, separate deploy approval, support and feedback.
Mark each applicable section confirmed, delegated or explicitly deferred; non-applicable requires a reason. No material unresolved blocker in approved scope.
