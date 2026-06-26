# ADR 0005: Confidence Calibration Heuristics

**Status:** Accepted
**Date:** 2026-06-25

## Context
We need to provide a confidence score alongside the semantic rank. Initially, a mathematical formula was proposed: `0.45*semantic_agreement + 0.30*deterministic_agreement + 0.15*evidence_coverage + 0.10*data_quality`.

## Decision
We explicitly acknowledge that these weights (0.45, 0.30, etc.) are **initial heuristics**, not statistically calibrated constants. Because we lack ground-truth labels for "correct" confidence, this formula is essentially a weighted guess.
We will subject the Confidence Calibration to the same **Scoring Configuration Framework** (Sensitivity Analysis) as the ranking weights.

## Consequences
- **Pros:** Prevents false precision. Forces us to validate the confidence metric during sensitivity analysis.
- **Cons:** The confidence score in V1 should be treated as an experimental directional signal rather than an absolute mathematical probability.
