import csv
import json
import os
from pathlib import Path
from src.engine.ranking import RankingEngine
from src.ingestion.pdf_parser import PDFParser
from src.models.candidate import Candidate

def load_candidates():
    candidates = []
    
    # Try loading from PDFs
    pdf_dir = Path("data/resumes")
    if pdf_dir.exists():
        for i, pdf_path in enumerate(pdf_dir.glob("*.pdf")):
            try:
                candidate = PDFParser.parse_to_candidate(str(pdf_path), f"PDF_CAND_{i}")
                candidates.append(candidate)
            except Exception as e:
                print(f"Error parsing {pdf_path}: {e}")
                
    # If no PDFs, fallback to golden dataset
    if not candidates:
        print("No PDFs found in data/resumes/. Falling back to golden dataset.")
        json_path = Path("evaluation/golden_dataset/case_03_tier5_promotion.json")
        if json_path.exists():
            with open(json_path, "r") as f:
                data = json.load(f)
                candidates = [Candidate(**c) for c in data["candidates"]]
                
    return candidates

def main():
    print("Initializing AI Recruiter Copilot (Ranking Engine)...")
    engine = RankingEngine()
    
    candidates = load_candidates()
    if not candidates:
        print("No candidates found. Exiting.")
        return
        
    jd_text = "Looking for a seasoned backend engineer with strong Python, FastAPI, and some Machine Learning experience. Ability to design scalable architecture is a must."
    
    print(f"Processing {len(candidates)} candidates against Job Description...")
    results = engine.score_candidates(candidates, jd_text)
    
    output_file = "ranked_output.csv"
    with open(output_file, mode='w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=[
            "candidate_id", "should_interview", "score", 
            "strengths", "risks", "interview_questions", "evidence"
        ])
        writer.writeheader()
        for r in results:
            r_flat = r.copy()
            r_flat["strengths"] = " | ".join(r["strengths"])
            r_flat["risks"] = " | ".join(r["risks"])
            r_flat["interview_questions"] = " | ".join(r["interview_questions"])
            # Simplify evidence string for CSV
            r_flat["evidence"] = f"[{len(r['evidence'])} items derived]"
            writer.writerow(r_flat)
            
    print(f"[SUCCESS] Processing complete! Output saved to {output_file}")
    
    if results:
        print("\n--- Top Candidate Copilot Summary ---")
        summary = {k: v for k, v in results[0].items() if k != "evidence"}
        print(json.dumps(summary, indent=2))

if __name__ == "__main__":
    main()

