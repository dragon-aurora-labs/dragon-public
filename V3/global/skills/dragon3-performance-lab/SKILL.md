---
name: dragon3-performance-lab
description: Measure and optimize frontend, backend, database, 3D, and resource usage.
---
Establish reproducible baseline, workload, environment, p50/p95/p99, throughput, errors, bundle bytes, LCP/CLS/INP when measurable, memory and frame times. Profile before changing: DevTools/Lighthouse, React Profiler, database EXPLAIN, k6/Locust, language profiler. Select largest bottleneck; change one factor; repeat measurements, compare and preserve quality. Use production-like builds. Never run load against external services or local GPU training for SwimTrack X. Keep budgets agreed per project; no invented metrics. Document tradeoffs and rollback.
