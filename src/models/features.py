from pydantic import BaseModel, Field
from typing import List, Dict
from src.models.provenance import ProvenanceRecord

class CandidateFeatures(BaseModel):
    candidate_id: str
    
    # Pre-computed deterministic signals (for Stage 1 fast filtering)
    has_target_title: bool = False
    has_recsys_keyword: bool = False  # E.g. "recommendation", "retrieval", "search", "ranking"
    
    # Extracted / Normalized Features
    extracted_skills: List[str] = Field(default_factory=list)
    leadership_months: int = 0
    
    # Provenance Graph: mapping feature name to its evidence chain
    provenance_graph: Dict[str, List[ProvenanceRecord]] = Field(default_factory=dict)
