# ADR 0009: Embedding Determinism and Hardware Drift

**Status:** Accepted
**Date:** 2026-06-25

## Context
We previously stated that our Semantic Matching layer is deterministic when "pinned via seed". However, embedding models running on hardware can suffer from floating-point non-associativity across different batch sizes or padding variations. This means identical seeds can still produce microscopic embedding drift, potentially flipping closely ranked candidates.

## Decision
We cannot guarantee absolute bit-wise determinism solely by pinning random seeds. We must enforce determinism via strict **Batch Geometry Pinning** (enforcing identical batch sizes/padding during inference). 

Furthermore, our Golden Dataset regression tests will enforce a two-tier determinism check:
1. **Rank-Order Hash Equality (Exact):** Asserts via `hashlib` that the final ordering of candidates did not flip.
2. **Raw-Score Equality within Tolerance:** Asserts via `np.allclose(rtol=1e-5)` that underlying score drift remains within acceptable hardware noise bounds.

## Consequences
- **Pros:** Prevents silent rank-flips in production caused by microscopic drift on different batch sizes.
- **Cons:** Golden Dataset tests may become brittle if we deliberately change batching strategies for performance reasons.
