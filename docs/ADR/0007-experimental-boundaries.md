# ADR 0007: Experimental Code Boundaries

**Status:** Accepted
**Date:** 2026-06-25

## Context
Ranking systems often suffer from "notebook rot" where logic developed in Jupyter notebooks (`experiments/`) quietly diverges from the production engine (`src/`), leading to unexplainable benchmark failures.

## Decision
We enforce a strict boundary: **No logic in `experiments/` is considered production code.** Anything developed in a notebook must be explicitly ported into `src/engine/` or `src/feature_pipeline/` and backed by unit tests before it can affect the Golden Dataset benchmarks.

## Consequences
- **Pros:** Guarantees reproducibility and maintains the integrity of the core ranking engine.
- **Cons:** Adds friction for data scientists wanting to quickly deploy notebook-based tweaks.
