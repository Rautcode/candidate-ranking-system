# ADR 0003: Scoring Configuration Framework

**Status:** Accepted
**Date:** 2026-06-25

## Context
We lack explicit recruiter feedback labels (e.g., "Candidate A is better than Candidate B"). Therefore, using a traditional ML "Weight Optimizer" would lack an objective function.

## Decision
We will implement a **Scoring Configuration Framework** rather than an ML optimizer. Weights are defined via configuration files and validated against a Golden Evaluation Dataset using Sensitivity Analysis to ensure robustness and prevent overfitting to a single edge case.

## Consequences
- **Pros:** Transparent, mathematically sound, and avoids the trap of "hand-tuning disguised as ML".
- **Cons:** Requires manual creation of the Golden Evaluation Dataset to ensure the weights actually reflect recruiter preferences.
