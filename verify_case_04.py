import json
from pathlib import Path
from src.engine.ranking import RankingEngine
from src.models.candidate import Candidate

def verify_case_04():
    engine = RankingEngine()
    filepath = Path("evaluation/golden_dataset/case_04_availability_gating.json")
    
    with open(filepath, "r") as f:
        data = json.load(f)
        candidate = Candidate(**data["candidates"][0])
        
    print(f"Candidate: {candidate.candidate_id}")
    print(f"Notice Period Days: {candidate.redrob_signals.get('notice_period_days')}")
    print(f"Last Active Date: {candidate.redrob_signals.get('last_active_date')}")
    print("-" * 50)
    
    results = engine.score_candidates([candidate], "Looking for an AI engineer to build RAG.")
    
    print(f"Score: {results[0]['score']}")
    print(f"Reasoning:\n{results[0]['reasoning']}")
    
if __name__ == "__main__":
    verify_case_04()
