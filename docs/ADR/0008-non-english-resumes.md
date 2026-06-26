# ADR 0008: Non-English Resume Handling

**Status:** Accepted
**Date:** 2026-06-25

## Context
Candidates may submit resumes in regional languages or bilingual formats. 

## Decision
Handling Non-English resumes is explicitly **out of scope for V1**. Our selected embedding model (`BAAI/bge-small-en-v1.5`) is strictly tuned for English. 

## Consequences
- **Pros:** Prevents garbage-in/garbage-out (GIGO) where the model outputs meaningless proximity scores for unsupported languages.
- **Cons:** Requires a strict user-facing failure contract to prevent "invisible candidates".

## Failure-Mode Contract
To ensure a "graceful" failure, candidates with non-English resumes **will not be silently dropped**. They will be assigned a row in the final `ranked_output.csv` with a clear status flag (`status="UNSUPPORTED_LANGUAGE"`). They will bypass the scoring layers and appear explicitly as "unscored but present." This prevents the critical failure mode of candidates mysteriously vanishing from the recruiter's system.
