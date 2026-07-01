from typing import Dict, List
import hashlib
import re
from src.models.candidate import Candidate
from src.models.features import CandidateFeatures
from src.models.provenance import ProvenanceRecord
from src.engine.ontology import SkillOntology

class FeaturePipeline:
    def __init__(self):
        # In-process memoization only (ADR 0006)
        self._cache: Dict[str, CandidateFeatures] = {}
        
        self.ontology = SkillOntology()
        
        # Precompile regex for boundary-aware leadership detection
        self._leadership_regex = re.compile(r'\b(lead|manager|director|head|principal|staff|vp|chief)\b', re.IGNORECASE)
        
        # Fast Stage 1 Filter regexes (boundary-aware to avoid "rag" in "storage" or "search" in "research")
        self._target_title_regex = re.compile(r'\b(backend|software|machine learning|ml|data|ai)\b', re.IGNORECASE)
        self._recsys_regex = re.compile(r'\b(recommendation|recsys|ranking|retrieval|search|pinecone|rag)\b', re.IGNORECASE)
        
    def _compute_hash(self, text: str) -> str:
        return hashlib.sha256(text.encode('utf-8')).hexdigest()
        
    def _candidate_hash(self, candidate: Candidate) -> str:
        return self._compute_hash(candidate.model_dump_json())

    def process(self, candidate: Candidate) -> CandidateFeatures:
        c_hash = self._candidate_hash(candidate)
        cache_key = f"{candidate.candidate_id}_{c_hash}"
        
        if cache_key in self._cache:
            return self._cache[cache_key]
            
        features = CandidateFeatures(candidate_id=candidate.candidate_id)
        
        # 1. Deterministic Signals for Stage 1 Pre-Filter
        title_match = self._target_title_regex.search(candidate.profile.current_title)
        if title_match:
            features.has_target_title = True
            
            # Attach Provenance for target title
            doc_hash = self._compute_hash(candidate.profile.current_title)
            features.provenance_graph.setdefault("has_target_title", []).append(
                ProvenanceRecord(
                    feature_name="has_target_title",
                    source_type="Profile Current Title",
                    span_start=title_match.start(),
                    span_end=title_match.end(),
                    source_doc_hash=doc_hash,
                    model_version="feature_pipeline_v1",
                    raw_score=1.0,
                    confidence=1.0
                )
            )
            
        # Check profile summary and headline with boundary-aware regex
        profile_texts = [
            ("Profile Summary", candidate.profile.summary),
            ("Profile Headline", candidate.profile.headline)
        ]
        
        for source_name, text in profile_texts:
            if text:
                for match in self._recsys_regex.finditer(text):
                    features.has_recsys_keyword = True
                    doc_hash = self._compute_hash(text)
                    
                    features.provenance_graph.setdefault("has_recsys_keyword", []).append(
                        ProvenanceRecord(
                            feature_name="has_recsys_keyword",
                            source_type=source_name,
                            span_start=match.start(),
                            span_end=match.end(),
                            source_doc_hash=doc_hash,
                            model_version="feature_pipeline_v1",
                            raw_score=1.0,
                            confidence=1.0 
                        )
                    )
        
        # Check all career history descriptions
        for role in candidate.career_history:
            if role.description:
                doc_hash = None
                for match in self._recsys_regex.finditer(role.description):
                    features.has_recsys_keyword = True
                    if doc_hash is None:
                        doc_hash = self._compute_hash(role.description)
                    
                    features.provenance_graph.setdefault("has_recsys_keyword", []).append(
                        ProvenanceRecord(
                            feature_name="has_recsys_keyword",
                            source_type="CareerHistory Description",
                            span_start=match.start(),
                            span_end=match.end(),
                            source_doc_hash=doc_hash,
                            model_version="feature_pipeline_v1",
                            raw_score=1.0,
                            confidence=1.0
                        )
                    )
                    
        # 2. Skill Normalization, Ontology Expansion & Provenance
        explicit_skills = [s.name.lower() for s in candidate.skills]
        expanded_skills = self.ontology.expand_skills(explicit_skills)
        features.extracted_skills = list(expanded_skills.keys())
        
        for skill_name, confidence in expanded_skills.items():
            doc_hash = self._compute_hash(skill_name)
            features.provenance_graph.setdefault(f"skill_{skill_name}", []).append(
                ProvenanceRecord(
                    feature_name=f"skill_{skill_name}",
                    source_type="Ontology Inference" if skill_name not in explicit_skills else "Candidate Skills Array",
                    span_start=0,
                    span_end=len(skill_name),
                    source_doc_hash=doc_hash,
                    model_version="feature_pipeline_v1",
                    raw_score=1.0,
                    confidence=confidence
                )
            )
            
        # 3. Leadership computation
        for role in candidate.career_history:
            match = self._leadership_regex.search(role.title)
            if match:
                features.leadership_months += role.duration_months
                
                doc_hash = self._compute_hash(role.title)
                features.provenance_graph.setdefault("leadership_months", []).append(
                    ProvenanceRecord(
                        feature_name="leadership_months",
                        source_type="CareerHistory Title",
                        span_start=match.start(),
                        span_end=match.end(),
                        source_doc_hash=doc_hash,
                        model_version="feature_pipeline_v1",
                        raw_score=float(role.duration_months),
                        confidence=1.0
                    )
                )
                
        self._cache[cache_key] = features
        return features
