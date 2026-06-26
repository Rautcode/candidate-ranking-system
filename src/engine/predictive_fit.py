from src.models.candidate import Candidate
from typing import List, Dict

class PredictiveFitModel:
    """
    Calculates a CompanyFitMultiplier by comparing a candidate's traits
    against a dataset of historically successful hires at the specific company.
    """
    def __init__(self, company_id: str = "default_company"):
        self.company_id = company_id
        self._load_company_success_profile()
        
    def _load_company_success_profile(self):
        # Mocking the historical dataset of top performers for this company.
        # In production, this pulls from the ATS historical database.
        self.success_traits = {
            "target_companies": ["Acme Corp", "TechNova", "Stripe", "Globex Inc"],
            "target_universities": ["Stanford", "MIT", "Generic Institute of Technology", "Generic University"],
            "ideal_tenure_min": 18,
            "ideal_tenure_max": 48
        }
        
    def calculate_multiplier(self, candidate: Candidate, trajectory_data: Dict[str, float]) -> float:
        multiplier = 1.0
        
        # 1. Company Lineage Match
        for role in candidate.career_history:
            if role.company in self.success_traits["target_companies"]:
                multiplier += 0.15
                break # Cap the boost
                
        # 2. Tenure Match
        avg_tenure = trajectory_data.get("average_tenure_months", 0.0)
        if self.success_traits["ideal_tenure_min"] <= avg_tenure <= self.success_traits["ideal_tenure_max"]:
            multiplier += 0.10
            
        # 3. University Match (if education is in the model, though currently we don't strictly require it in Candidate)
        # Assuming we eventually parse education into the candidate model
        if hasattr(candidate, "education") and candidate.education:
            for edu in candidate.education:
                if edu.institution in self.success_traits["target_universities"]:
                    multiplier += 0.10
                    break
                    
        return multiplier
