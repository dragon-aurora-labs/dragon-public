---
name: dragon3-workflow-design
description: Map user journeys, state transitions, permissions, and operational failure
  scenarios.
---
For each workflow identify trigger, actors, preconditions, happy path, decision branches, data writes, side effects, state transitions, invariants and terminal states. Use a transition table: from, event, actor, guard, to, side effect, rejection behavior, audit event. Test duplicate events, concurrent changes, timeout, retries, cancellation, partial failure, permission denial and recovery. Ask about business-policy decisions (e.g. refund or approval), not technical facts already verified. Separate UI navigation from business state. Present Mermaid or a plain table and scenario examples; get user confirmation. Never use real production systems or payments to validate.
