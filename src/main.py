import json
import csv
import argparse
import sys
from pathlib import Path
from src.engine.ranking import RankingEngine
from src.engine.stage0_honeypot import HoneypotFilter
from src.models.candidate import Candidate
import logging

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(message)s')

def load_dataset(filepath: str):
    path = Path(filepath)
    if not path.exists():
        logging.error(f"Dataset not found at {filepath}")
        sys.exit(1)
        
    logging.info(f"Loading candidate data from {filepath}...")
    with open(path, "r") as f:
        # Assuming the Redrob payload is either a direct array of candidates or wrapped in a 'candidates' object
        data = json.load(f)
        candidate_list = data.get("candidates", data) if isinstance(data, dict) else data
        return [Candidate(**c) for c in candidate_list]

def main():
    parser = argparse.ArgumentParser(description="Redrob Candidate Ranking Engine (RIE)")
    parser.add_argument("--dataset", type=str, default="data/candidate_data.json", help="Path to the JSON candidate dataset.")
    parser.add_argument("--jd", type=str, default="data/jd.txt", help="Path to the Job Description text file.")
    parser.add_argument("--output", type=str, default="submission.csv", help="Path to output the final CSV.")
    args = parser.parse_args()
    
    # Load JD
    jd_path = Path(args.jd)
    if not jd_path.exists():
        logging.warning(f"Job Description file not found at {args.jd}. Using default fallback JD.")
        jd_text = "Looking for a seasoned backend engineer to build scalable recommendation systems, ranking, and retrieval pipelines."
    else:
        with open(jd_path, "r") as f:
            jd_text = f.read()

    candidates = load_dataset(args.dataset)
    
    # Stage 0: Honeypot Filter
    logging.info("Executing Stage 0: Honeypot Filtering...")
    valid_candidates = []
    dropped_count = 0
    for c in candidates:
        is_honeypot, _ = HoneypotFilter.is_honeypot(c)
        if is_honeypot:
            dropped_count += 1
        else:
            valid_candidates.append(c)
            
    logging.info(f"Stage 0 Dropped {dropped_count} candidates. {len(valid_candidates)} survivors moving to structural evaluation.")
    
    # Ranking Engine (Stages 1, 2, 3)
    logging.info("Executing Ranking Engine (Fast Pre-Filter, Semantic Matching, Configured Scoring)...")
    engine = RankingEngine()
    results = engine.score_candidates(valid_candidates, jd_text)
    
    # Enforce exactly 100 rows for Redrob submission specifications
    top_100 = results[:100]
    
    if len(top_100) < 100:
        logging.warning(f"CRITICAL: Engine produced only {len(top_100)} valid candidates. Hackathon spec requires exactly 100 rows.")
    
    logging.info(f"Writing exactly {len(top_100)} ranked candidates to {args.output}...")
    with open(args.output, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["candidate_id", "score", "reasoning"])
        for r in top_100:
            writer.writerow([r["candidate_id"], r["score"], r["reasoning"]])
            
    logging.info("Submission generation complete!")

if __name__ == "__main__":
    main()
