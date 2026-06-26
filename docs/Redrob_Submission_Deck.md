# Redrob Candidate Ranking Engine (RIE)
**Final Submission Deck**

---

## Slide 1: Executive Summary
**Objective**: Rank 100K candidates for an elite Backend/RecSys role within a strict 5-minute CPU-only compute budget, neutralizing adversarial profiles.
**Our Solution**: A 4-Stage Mechanically Bounded Pipeline.
1. **Stage 0 (Honeypot Filter)**: Defends against structurally impossible padding.
2. **Stage 1 (Fast Pre-Filter)**: Coarse regex filter to protect the compute budget.
3. **Stage 2 (Semantic Ranker)**: `BAAI/bge-small-en-v1.5` on CPU for deep alignment.
4. **Stage 3 (Evidence Engine)**: ADR 0005 scoring combining semantics, provenance, and availability.

---

## Slide 2: Adversarial Defense (Stage 0 & 1)
**The Problem**: Keyword stuffing and fabricated timelines bypass naive semantic models.
**The Fix**:
- **Chronological Verification**: Drops candidates with >365 days of employment overlap or impossible duration-to-experience ratios.
- **Span-Bound Provenance**: The Engine does not rely on raw skill counts. It extracts explicit span-bounds for keywords (`\b`) mapped directly to the original JSON text to calculate `evidence_coverage`.

---

## Slide 3: The "Tier 5" Candidate Protection
**The Problem**: Standard title-matching gates exclude elite engineers with unconventional titles.
**The Fix**: 
- Stage 1 uses a dual-gate (Target Title **OR** RecSys Keyword). 
- If a candidate has no targeted title but lists "Retrieval Augmented Generation" in a past career description, they automatically bypass the strict title filter and reach the Semantic Ranker.

---

## Slide 4: Multiplicative Trust Scoring (Stage 3)
Instead of additive points, Availability and Trust signals function as structural decay gates bounded by a `MULTIPLIER_FLOOR` of 0.1 to protect perfect technical fits from being completely zeroed.
- `recruiter_response_rate` (Direct multiplier)
- `notice_period_days` > 60 (0.5x penalty)
- `days_since_active` > 180 (0.8x penalty against a hardcoded Reference Date)

---

## Slide 5: The Golden Dataset & Reproducibility
Our pipeline is mathematically hardened against regressions.
- **Golden Test Suite**: 6 handcrafted JSON fixtures that explicitly test the exact mechanism of failure (e.g. Stage 1 keyword drop vs Stage 3 semantic suppression).
- **Reproducibility**: The `scripts/reproducibility.py` script locks a cryptographic SHA-256 hash of the dataset, environment, and configuration to guarantee bitwise reproducibility for the panel.
