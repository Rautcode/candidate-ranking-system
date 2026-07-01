import csv
import json
import re
from pathlib import Path
from src.engine.ranking import RankingEngine
from src.models.candidate import Candidate

# Precompile Stage 1 fast structural filters
TARGET_TITLE_REGEX = re.compile(r'\b(backend|software|machine learning|ml|data|ai)\b', re.IGNORECASE)
RECSYS_REGEX = re.compile(r'\b(recommendation|recsys|ranking|retrieval|search|pinecone|rag)\b', re.IGNORECASE)

def fast_stage1_filter(data: dict) -> bool:
    """Returns True if the raw dictionary passes Stage 1 heuristics"""
    profile = data.get("profile") or {}
    
    current_title = profile.get("current_title") or ""
    if TARGET_TITLE_REGEX.search(current_title):
        return True
        
    summary = profile.get("summary") or ""
    headline = profile.get("headline") or ""
    
    if RECSYS_REGEX.search(summary) or RECSYS_REGEX.search(headline):
        return True
        
    for role in data.get("career_history", []):
        desc = role.get("description") or ""
        if RECSYS_REGEX.search(desc):
            return True
            
    return False

def load_candidates():
    # Use the official 100K JSONL dataset
    jsonl_path = Path(r"C:\Users\Admin\Downloads\[PUB] India_runs_data_and_ai_challenge (1)\[PUB] India_runs_data_and_ai_challenge\India_runs_data_and_ai_challenge\candidates.jsonl")
    
    if not jsonl_path.exists():
        print(f"Error: Could not find strict JSON schema input at {jsonl_path}")
        return [], []
        
    survivors = []
    dropped_raw = []
    
    with open(jsonl_path, "r", encoding="utf-8") as f:
        for line in f:
            if line.strip():
                try:
                    data = json.loads(line)
                    if fast_stage1_filter(data):
                        survivors.append(Candidate(**data))
                    else:
                        c_id = data.get("candidate_id", "UNKNOWN")
                        dropped_raw.append(c_id)
                except Exception as e:
                    print(f"Skipping malformed row: {e}")
                    
    return survivors, dropped_raw

def main():
    print("Initializing AI Recruiter Copilot (Ranking Engine)...")
    engine = RankingEngine()
    
    candidates, dropped_ids = load_candidates()
    if not candidates and not dropped_ids:
        return
        
    jd_text = "Looking for a seasoned backend engineer with strong Python, FastAPI, and some Machine Learning experience. Ability to design scalable architecture is a must."
    
    print(f"Processing {len(candidates)} surviving candidates against Job Description...")
    results = engine.score_candidates(candidates, jd_text, pre_dropped_ids=dropped_ids)
    
    output_file = "ranked_output.csv"
    with open(output_file, mode='w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=[
            "candidate_id", "rank", "score", "reasoning"
        ])
        writer.writeheader()
        
        # Enforce exact format required by validate_submission.py
        for i, r in enumerate(results, start=1):
            writer.writerow({
                "candidate_id": r["candidate_id"],
                "rank": i,
                "score": f"{r['score']:.4f}",
                "reasoning": r["reasoning"]
            })
            
    print(f"[SUCCESS] Processing complete! {len(results)} ranked outputs saved to {output_file}")

if __name__ == "__main__":
    main()

