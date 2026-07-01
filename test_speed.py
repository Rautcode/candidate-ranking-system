import json
import time
from pathlib import Path
from src.models.candidate import Candidate

def run_test():
    jsonl_path = Path(r"C:\Users\Admin\Downloads\[PUB] India_runs_data_and_ai_challenge (1)\[PUB] India_runs_data_and_ai_challenge\India_runs_data_and_ai_challenge\candidates.jsonl")
    
    print("Testing pure JSON loading...")
    start = time.time()
    raw_dicts = []
    with open(jsonl_path, "r", encoding="utf-8") as f:
        for i, line in enumerate(f):
            if i >= 10000:
                break
            raw_dicts.append(json.loads(line))
    print(f"Loaded 10,000 JSON rows in {time.time()-start:.2f}s")
    
    print("Testing Pydantic validation...")
    start = time.time()
    for d in raw_dicts:
        Candidate(**d)
    print(f"Parsed 10,000 Pydantic models in {time.time()-start:.2f}s")

if __name__ == "__main__":
    run_test()
