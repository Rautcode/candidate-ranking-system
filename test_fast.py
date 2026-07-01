import json
import time
from pathlib import Path

def fast_stage1_filter_string(data: dict) -> bool:
    profile = data.get("profile") or {}
    
    current_title = (profile.get("current_title") or "").lower()
    if any(k in current_title for k in ["backend", "software", "machine learning", "ml", "data", "ai"]):
        return True
        
    summary = (profile.get("summary") or "").lower()
    headline = (profile.get("headline") or "").lower()
    
    recsys_keys = ["recommendation", "recsys", "ranking", "retrieval", "search", "pinecone", "rag"]
    
    if any(k in summary for k in recsys_keys) or any(k in headline for k in recsys_keys):
        return True
        
    for role in data.get("career_history", []):
        desc = (role.get("description") or "").lower()
        if any(k in desc for k in recsys_keys):
            return True
            
    return False

def test_filter():
    jsonl_path = Path(r"C:\Users\Admin\Downloads\[PUB] India_runs_data_and_ai_challenge (1)\[PUB] India_runs_data_and_ai_challenge\India_runs_data_and_ai_challenge\candidates.jsonl")
    survivors = 0
    total = 0
    start = time.time()
    
    with open(jsonl_path, "r", encoding="utf-8") as f:
        for line in f:
            if line.strip():
                total += 1
                data = json.loads(line)
                if fast_stage1_filter_string(data):
                    survivors += 1
                    
    print(f"Time: {time.time()-start:.2f}s")
    print(f"Total: {total}")
    print(f"Survivors: {survivors} ({(survivors/total)*100:.2f}%)")

if __name__ == "__main__":
    test_filter()
