import time
import json
import logging
from pathlib import Path
from src.engine.ranking import RankingEngine
from src.engine.stage0_honeypot import HoneypotFilter
from src.models.candidate import Candidate

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(message)s')

def run_benchmark(target_count=100_000):
    logging.info(f"Starting Benchmark Harness for {target_count} candidates...")
    
    # 1. Load a base candidate template from golden dataset to duplicate
    fixture_path = Path("evaluation/golden_dataset/case_03_tier5_promotion.json")
    if not fixture_path.exists():
        logging.error(f"Cannot find fixture at {fixture_path}. Ensure it exists.")
        return
        
    with open(fixture_path, "r") as f:
        data = json.load(f)
        base_dict = data["candidates"][0]
        
    logging.info(f"Generating {target_count} synthetic candidate models in-memory...")
    start_gen = time.time()
    
    candidates = []
    # We will generate clones but mutate their ID and slightly mutate their titles so Stage 1 filters them realistically
    # Let's say 90% are marketing/sales (dropped by Stage 1), 10% are engineering (reach Stage 2)
    for i in range(target_count):
        c_dict = base_dict.copy()
        c_dict["candidate_id"] = f"CAND_{10000000 + i}"
        
        # Mutate to force 90% into the Stage 1 drop pool to simulate realistic survival rates
        if i % 10 != 0:
            c_dict["profile"] = c_dict["profile"].copy()
            c_dict["profile"]["current_title"] = "Marketing Manager"
            # Remove recsys keywords from descriptions
            c_dict["career_history"] = []
            
        candidates.append(Candidate(**c_dict))
        
    gen_time = time.time() - start_gen
    logging.info(f"Generated {target_count} candidates in {gen_time:.2f}s.")
    
    # 2. Benchmark Stage 0
    logging.info("Executing Stage 0 (Honeypot Filter)...")
    start_s0 = time.time()
    
    valid_candidates = []
    dropped_s0 = 0
    for c in candidates:
        is_honeypot, _ = HoneypotFilter.is_honeypot(c)
        if is_honeypot:
            dropped_s0 += 1
        else:
            valid_candidates.append(c)
            
    s0_time = time.time() - start_s0
    logging.info(f"Stage 0 complete in {s0_time:.2f}s. Dropped {dropped_s0}. Survivors: {len(valid_candidates)}")
    
    # 3. Benchmark Ranking Engine (Stage 1-3)
    logging.info("Executing Ranking Engine (Stage 1 pre-filter, Stage 2 semantic, Stage 3 scoring)...")
    engine = RankingEngine()
    jd_text = "Looking for a seasoned backend engineer to build scalable recommendation systems, retrieval pipelines, and search ranking algorithms."
    
    start_rank = time.time()
    results = engine.score_candidates(valid_candidates, jd_text)
    rank_time = time.time() - start_rank
    
    # Analyze results
    stage1_drops = len([r for r in results if r["score"] == 0.0])
    scored = len(results) - stage1_drops
    
    logging.info(f"Ranking complete in {rank_time:.2f}s.")
    logging.info(f"Stage 1 Drops: {stage1_drops}")
    logging.info(f"Semantically Scored (Stage 2/3): {scored}")
    
    total_time = s0_time + rank_time
    logging.info(f"TOTAL PIPELINE EXECUTION TIME: {total_time:.2f}s for {target_count} candidates.")
    
    current, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    peak_mb = peak / 10**6
    logging.info(f"PEAK MEMORY USAGE: {peak_mb:.2f} MB")
    
    if total_time > 300:
        logging.error("FAILED: Exceeded 5-minute CPU constraint.")
    elif peak_mb > 16000:
        logging.error("FAILED: Exceeded 16GB RAM constraint.")
    else:
        logging.info("PASSED: Pipeline successfully executed within constraints.")

if __name__ == "__main__":
    import tracemalloc
    tracemalloc.start()
    run_benchmark(100_000)
