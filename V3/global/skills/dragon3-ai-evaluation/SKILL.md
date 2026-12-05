---
name: dragon3-ai-evaluation
description: Evaluate LLM, agent, RAG and ML model quality on representative held-out
  tasks.
---
Define task, baseline, dataset split, metrics and pass thresholds before experiments. Use held-out data, leakage checks and reproducible versions/seeds. For agents measure task success, tool correctness, human interventions, latency and reported tokens/cost; same tasks and settings across models. For RAG separate retrieval recall/precision from grounded generation and abstention. Use deterministic assertions where possible, human-reviewed rubric where not. Consider Promptfoo, DeepEval, Ragas or project-native tests only after checking compatibility and approval. Do not use private data or live paid evaluations without authorization. Record failures and uncertainty; no fabricated score or leaderboard.
