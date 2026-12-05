---
name: dragon3-rag-memory
description: Design retrieval-backed project knowledge and RAG systems with provenance
  and evaluation.
---
Separate project source of truth from working notes and experience. Define chunks by semantic boundaries, metadata for file/version/decision, access controls and deletion. Evaluate exact search baseline before embeddings; hybrid retrieval only if evidence supports it. Use citations/provenance, stale-document invalidation, deduplication, refusal/abstention and prompt-injection isolation. Track recall@k and grounded answer quality. Never index secrets or send project data to external embeddings without permission. Prefer compact Markdown ledger for small projects; persistent vector store is optional and not installed by this skill.
