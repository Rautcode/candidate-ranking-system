import json
from pathlib import Path
from main import fast_stage1_filter

def test_filter():
    jsonl_path = Path(r"C:\Users\Admin\Downloads\[PUB] India_runs_data_and_ai_challenge (1)\[PUB] India_runs_data_and_ai_challenge\India_runs_data_and_ai_challenge\candidates.jsonl")
    survivors = 0
    total = 0
    with open(jsonl_path, "r", encoding="utf-8") as f:
        for line in f:
            if line.strip():
                total += 1
                data = json.loads(line)
                if fast_stage1_filter(data):
                    survivors.append(data) if isinstance(survivors, list) else None  # wait, just counting
                    survivors += 1
                    
    print(f"Total: {total}")
    print(f"Survivors: {survivors} ({(survivors/total)*100:.2f}%)")

if __name__ == "__main__":
    test_filter()
