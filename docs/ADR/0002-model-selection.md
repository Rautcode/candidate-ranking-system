# ADR 0002: Model Selection

**Status:** Accepted
**Date:** 2026-06-25

## Context
We need to calculate semantic similarity between Job Descriptions and Candidate Profiles. We require a model that is fast, open-source, and has high quality on retrieval tasks.

## Decision
We will use `BAAI/bge-small-en-v1.5` via the `sentence-transformers` library, orchestrated by a `ModelRegistry`.

## Consequences
- **Pros:** State-of-the-art performance for its size (384 dimensions). Extremely fast on CPU, making it perfect for processing 100k+ candidates without GPU bottlenecks.
- **Cons:** May struggle with extremely long resumes (context window limit). Addressed by summarizing/chunking inputs in the Feature Pipeline.
