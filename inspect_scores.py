import json
from pathlib import Path
from src.engine.ranking import RankingEngine
from src.models.candidate import Candidate

def run_inspection():
    engine = RankingEngine()
    
    # Check Case 3
    path = Path("evaluation/golden_dataset/case_03_tier5_promotion.json")
    with open(path, "r") as f:
        data = json.load(f)
    candidate = Candidate(**data["candidates"][0])
    
    jd = "Seeking engineer to build recommendation and ranking systems."
    features = engine.feature_pipeline.process(candidate)
    roles = [[r.description for r in candidate.career_history if r.description]]
    
    print("\n--- CASE 03 ---")
    print(f"Candidate: {candidate.profile.anonymized_name}")
    print(f"Roles:")
    for i, role in enumerate(candidate.career_history):
        if role.description:
            print(f"  [{i}] {role.title} at {role.company}: {role.description}")
            
    res = engine.semantic_matcher.compute_agreement(jd, roles)
    sem_score, winning_idx = res[0]
    print(f"\nSemantic Matcher Output: score={sem_score:.4f}, winning_idx={winning_idx}")
    
    if winning_idx >= 0:
        win_role = candidate.career_history[winning_idx]
        print(f"Winning Role Selected: {win_role.title} at {win_role.company}")
        
    final_results = engine.score_candidates([candidate], jd)
    print(f"Final Reasoning String:\n{final_results[0]['reasoning']}")
    
if __name__ == "__main__":
    run_inspection()
