# ADR 0004: Explainability and Provenance Tracking

**Status:** Accepted
**Date:** 2026-06-25

## Context
Recruiters cannot trust a black-box score. Enterprise AI requires full traceability, answering "Why was this candidate ranked here?"

## Decision
We will implement a **Ranking Evidence Engine**. Every final score must trace its origins through a Provenance Graph: `Feature -> Source -> Sentence -> Model Version -> Confidence`. 
Confidence is mathematically calibrated (`0.45 * semantic_agreement + 0.30 * deterministic_agreement + 0.15 * evidence_coverage + 0.10 * data_quality`).

## Consequences
- **Pros:** Fosters high trust with end-users. Simplifies debugging. Meets enterprise production standards.
- **Cons:** Increases memory footprint during processing as provenance metadata must be attached and propagated for every candidate object.
