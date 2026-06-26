from pydantic import BaseModel, Field
from typing import Optional

class ProvenanceRecord(BaseModel):
    feature_name: str
    source_type: str  # e.g., "Resume", "Project Profile", "Deterministic Rule"
    
    # Text Tracking (Strict Span + Hash approach)
    # We DO NOT store duplicate sentence strings to avoid normalization drift.
    span_start: Optional[int] = None        # Start offset in the canonical source text
    span_end: Optional[int] = None          # End offset
    source_doc_hash: Optional[str] = None   # Ensures offsets resolve against the exact text version
    
    # System Tracking
    model_version: str  # e.g., "BAAI/bge-small-en-v1.5", "rule_engine_v1.0"
    
    # Scoring
    raw_score: float
    confidence: float
