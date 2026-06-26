# ADR 0006: Feature Pipeline Scope and Limitations

**Status:** Accepted
**Date:** 2026-06-25

## Context
Enterprise AI systems often use persistent Feature Stores (like Feast or Tecton) to version features across runs and prevent recomputation.

## Decision
For V1 of this challenge, we will use an **in-memory Feature Engineering Pipeline** with session-level caching only. 

## Consequences
- **Pros:** Drastically simplifies deployment and infrastructure overhead for the hackathon submission.
- **Cons:** No feature versioning across different runs. We lose the ability to easily diff candidate features between runs. Recomputation cost is incurred on every cold start. This is acceptable for batch-processing offline, but would require a migration to a persistent store for a real-time API.
