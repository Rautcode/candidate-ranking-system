# ADR 0001: Ranking Strategy

**Status:** Accepted
**Date:** 2026-06-25

## Context
We need to rank candidates for a job description. A pure LLM-based approach is slow and prone to hallucination. A pure keyword-based approach misses semantic relevance.

## Decision
We will use a Multi-Stage Retrieval architecture:
1. **Feature Engineering Pipeline (Deterministic):** Extracts hard features (experience, exact skills).
2. **Semantic Ranking (Probabilistic):** Uses dense embeddings to calculate semantic similarity.
3. **Score Aggregation:** Combines both signals to produce a final rank.

## Consequences
- **Pros:** Highly scalable (can filter out obvious mismatches deterministically before running heavy embeddings). High accuracy.
- **Cons:** Requires tuning the aggregation weights (addressed in ADR 0003).
