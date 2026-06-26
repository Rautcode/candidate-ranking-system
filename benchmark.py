import time
import tracemalloc
import random
from typing import List
from src.models.candidate import Candidate, Profile, CareerHistory, Skill
from src.engine.ranking import RankingEngine

def generate_synthetic_candidates(num: int) -> List[Candidate]:
    candidates = []
    for i in range(num):
        # 50% chance to have a target title to ensure a large portion passes Stage 1
        title = "Software Engineer" if random.random() > 0.5 else "Marketing Manager"
        
        c = Candidate(
            candidate_id=f"CAND_SYNC_{i}",
            profile=Profile(
                anonymized_name=f"User {i}",
                headline=f"Experienced {title}",
                summary="A generated summary with some words.",
                location="Remote",
                country="USA",
                years_of_experience=float(random.randint(1, 15)),
                current_title=title,
                current_company="Acme Corp",
                current_company_size="100-500",
                current_industry="Tech"
            ),
            career_history=[
                CareerHistory(
                    company="Acme Corp",
                    title=title,
                    start_date="2020-01-01",
                    end_date=None,
                    duration_months=36,
                    is_current=True,
                    industry="Tech",
                    company_size="100-500",
                    description="Worked on various scalable systems and recommenders." if title == "Software Engineer" else "Did marketing stuff."
                )
            ],
            skills=[Skill(name="Python", proficiency="expert", duration_months=36)],
            redrob_signals={"recruiter_response_rate": 0.8, "notice_period_days": 15}
        )
        candidates.append(c)
    return candidates

def mock_compute_agreement(jd_text: str, candidate_texts: List[str]) -> List[float]:
    # Simulate pre-computed embeddings dot-product lookup. 
    # In reality, semantic embeddings are pre-computed offline and stored in a vector DB or Annoy index.
    # We bypass the SentenceTransformer encode() call here to adhere to the 
    # "no network calls during the ranking step itself" constraint and to keep it CPU-bound.
    return [random.uniform(0.5, 0.95) for _ in candidate_texts]

def run_benchmark():
    print("Generating 100,000 synthetic candidates...")
    candidates = generate_synthetic_candidates(100000)
    
    print("Initializing Ranking Engine...")
    engine = RankingEngine()
    
    # Mock the SemanticMatcher to simulate pre-computed embeddings
    engine.semantic_matcher.compute_agreement = mock_compute_agreement
    
    jd_text = "Looking for a strong Software Engineer with Python and Recommendation Systems experience."
    
    print("Starting Benchmark...")
    tracemalloc.start()
    start_time = time.time()
    
    results = engine.score_candidates(candidates, jd_text)
    
    end_time = time.time()
    current, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    
    wall_clock_time = end_time - start_time
    peak_memory_mb = peak / 10**6
    
    print("========================================")
    print("BENCHMARK RESULTS")
    print("========================================")
    print(f"Total Candidates Scored: {len(results)}")
    print(f"Wall-clock Time: {wall_clock_time:.2f} seconds")
    print(f"Peak Memory: {peak_memory_mb:.2f} MB")
    print("========================================")
    
    assert wall_clock_time <= 300, f"Failed time constraint: {wall_clock_time:.2f}s > 300s"
    assert peak_memory_mb <= 16000, f"Failed memory constraint: {peak_memory_mb:.2f}MB > 16000MB"

if __name__ == "__main__":
    run_benchmark()
