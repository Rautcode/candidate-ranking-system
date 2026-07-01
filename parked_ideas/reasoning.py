from typing import Dict, Any, List
from src.models.features import CandidateFeatures
from src.models.candidate import Candidate

class ReasoningEngine:
    """
    Generates deterministic strengths/risks and dynamic interview questions 
    based on the delta between the JD and the candidate's actual extracted features.
    """
    
    @staticmethod
    def generate_report(candidate: Candidate, features: CandidateFeatures, jd_text: str, trajectory_data: Dict[str, float]) -> Dict[str, Any]:
        strengths = []
        risks = []
        interview_questions = []
        
        # 1. Strengths
        if features.has_target_title:
            strengths.append(f"Holds highly relevant target engineering title ({candidate.profile.current_title}).")
        if features.has_recsys_keyword:
            strengths.append("Demonstrates direct, verifiable experience with recommendation systems or retrieval architecture.")
        if features.leadership_months > 12:
            strengths.append(f"Brings {features.leadership_months} months of explicit engineering leadership experience.")
        
        avg_tenure = trajectory_data.get("average_tenure_months", 0.0)
        if avg_tenure > 24:
            strengths.append(f"High career stability with an average tenure of {avg_tenure:.1f} months.")
            
        # 2. Risks
        if not features.has_recsys_keyword:
            risks.append("Lacks explicit mention of target domain (RecSys/RAG) in career history.")
        if avg_tenure > 0 and avg_tenure < 12:
            risks.append(f"Flight risk indicator: Average tenure is unusually short ({avg_tenure:.1f} months).")
            
        notice_days = candidate.redrob_signals.get("notice_period_days", 30)
        if notice_days > 60:
            risks.append(f"Long notice period ({notice_days} days) may block immediate hiring needs.")

        # 3. Dynamic Interview Questions (Mocked LLM Generation)
        # In a real environment, this would call an LLM with the JD and the extracted features.
        # For this CPU-bound pipeline constraint, we generate rule-based contextual questions.
        
        if not features.has_recsys_keyword:
            interview_questions.append(
                "I see you have strong backend experience, but the JD requires Recommendation Systems. Can you describe the most complex search or retrieval system you've scaled, even if it wasn't a formal RecSys?"
            )
        if "python" in features.extracted_skills and "fastapi" not in features.extracted_skills:
            interview_questions.append(
                "Our stack heavily relies on FastAPI. Given your Python background, how would you approach migrating a legacy Flask/Django service to async FastAPI?"
            )
        if trajectory_data.get("months_to_senior", 0) > 0 and trajectory_data["months_to_senior"] < 36:
            interview_questions.append(
                f"You reached a Senior role very quickly (in ~{trajectory_data['months_to_senior']:.1f} months). Can you walk me through a technical decision where you had to push back on product management to ensure system stability?"
            )
            
        if not interview_questions:
            interview_questions.append("Can you walk me through the architecture of the highest-throughput system you've designed?")

        return {
            "strengths": strengths if strengths else ["Solid foundational engineering background."],
            "risks": risks if risks else ["No major structural risks identified."],
            "interview_questions": interview_questions
        }
