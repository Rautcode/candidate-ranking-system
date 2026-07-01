import torch
from sentence_transformers import SentenceTransformer, util
from typing import List, Tuple

class SemanticMatcher:
    def __init__(self, model_name="BAAI/bge-small-en-v1.5"):
        self.model = SentenceTransformer(model_name)

    def _encode(self, texts: List[str]):
        return self.model.encode(texts, normalize_embeddings=True, show_progress_bar=False, convert_to_tensor=True)

    def compute_agreement(self, jd_text: str, candidates_roles: List[List[str]]) -> List[Tuple[float, int]]:
        """
        Computes semantic agreement using native batched encoding and Multi-Vector Max Pooling.
        Returns a list of (max_score, winning_role_index) for each candidate.
        """
        if not candidates_roles:
            return []
            
        jd_embedding = self._encode([jd_text])
        
        all_roles = []
        candidate_boundaries = []
        start_idx = 0
        
        for roles in candidates_roles:
            all_roles.extend(roles)
            candidate_boundaries.append((start_idx, len(all_roles)))
            start_idx = len(all_roles)
            
        if not all_roles:
            return [(0.0, -1) for _ in candidates_roles]
            
        all_role_embeddings = self._encode(all_roles)
        
        # Compute cosine similarities in one batched tensor operation
        cosine_scores = util.cos_sim(jd_embedding, all_role_embeddings)[0]
        
        results = []
        for start, end in candidate_boundaries:
            if start == end:
                results.append((0.0, -1))
            else:
                candidate_scores = cosine_scores[start:end]
                max_score_idx = torch.argmax(candidate_scores).item()
                max_score = candidate_scores[max_score_idx].item()
                results.append((max(0.0, float(max_score)), max_score_idx))
                
        return results
