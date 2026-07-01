from typing import List, Dict
import pandas as pd
from datetime import datetime
from src.models.candidate import Candidate
from src.utils.config import RIEConfig

class TrajectoryAnalyzer:
    """
    Analyzes career stability and promotion velocity.
    """
    
    @staticmethod
    def analyze(candidate: Candidate) -> Dict[str, float]:
        if not candidate.career_history:
            return {"average_tenure_months": 0.0, "months_to_senior": 0.0}
            
        data = []
        for role in candidate.career_history:
            start = datetime.strptime(role.start_date, "%Y-%m-%d") if role.start_date else RIEConfig.REFERENCE_DATE
            end = datetime.strptime(role.end_date, "%Y-%m-%d") if role.end_date else RIEConfig.REFERENCE_DATE
            
            # Identify if it's a senior role
            title_lower = role.title.lower()
            is_senior = any(keyword in title_lower for keyword in ["senior", "lead", "principal", "staff", "manager", "director", "head"])
            
            data.append({
                "start": start,
                "end": end,
                "duration_months": role.duration_months,
                "is_senior": is_senior
            })
            
        if not data:
            return {"average_tenure_months": 0.0, "months_to_senior": 0.0}
            
        df = pd.DataFrame(data)
        df = df.sort_values(by="start")
        
        avg_tenure = df["duration_months"].mean()
        
        # Calculate time to first senior role
        months_to_senior = 0.0
        senior_roles = df[df["is_senior"]]
        if not senior_roles.empty:
            first_senior_start = senior_roles.iloc[0]["start"]
            career_start = df.iloc[0]["start"]
            months_to_senior = (first_senior_start - career_start).days / 30.44
            
        return {
            "average_tenure_months": float(avg_tenure),
            "months_to_senior": float(months_to_senior)
        }
