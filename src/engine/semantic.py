from sentence_transformers import SentenceTransformer, util
from typing import List
import torch

class SemanticMatcher:
    def __init__(self, model_name="BAAI/bge-small-en-v1.5"):
        self.model = SentenceTransformer(model_name)

    def compute_agreement(self, jd_text: str, candidate_roles: List[List[str]]) -> List[float]:
        """
        Computes semantic agreement using Late Interaction (Max Pooling).
        Instead of aggregating all roles into one noisy string, we score each role against the JD
        and take the candidate's highest scoring role as their true capability ceiling.
        """
        if not candidate_roles:
            return []
            
        jd_embedding = self.model.encode(jd_text, convert_to_tensor=True)
        
        final_scores = []
        for roles in candidate_roles:
            if not roles:
                final_scores.append(0.0)
                continue
                
            role_embeddings = self.model.encode(roles, convert_to_tensor=True)
            cosine_scores = util.cos_sim(jd_embedding, role_embeddings)[0]
            
            # Max pooling: Take the highest similarity among all roles
            max_score = torch.max(cosine_scores).item()
            final_scores.append(max(0.0, float(max_score)))
            
        return final_scores
