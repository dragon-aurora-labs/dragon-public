---
name: dragon3-ai-safety
description: Evaluate authorized AI systems for prompt injection, data leaks, unsafe
  tool use and hallucination.
---
Define authorized test scope, synthetic data and threat model. Test untrusted retrieved content, malformed tool calls, least privilege, unauthorized data access, unsupported assertions and cross-tenant leakage. Require explicit source evidence or abstention for factual claims. Use inert examples and sandboxed test accounts; do not attack external services or extract secrets. Record expected vs observed behavior and remediation, rerun tests. Never treat LLM judge output as sole evidence for critical safety.
