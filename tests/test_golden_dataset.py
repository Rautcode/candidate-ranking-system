import pytest
import json
from pathlib import Path
from src.engine.ranking import RankingEngine
from src.engine.stage0_honeypot import HoneypotFilter
from src.models.candidate import Candidate

FIXTURES_DIR = Path("evaluation/golden_dataset/")

def load_fixture(filename: str):
    filepath = FIXTURES_DIR / filename
    if not filepath.exists():
        pytest.skip(f"Fixture {filename} not yet provided by user.")
    with open(filepath, "r") as f:
        data = json.load(f)
        return [Candidate(**c) for c in data["candidates"]]

@pytest.fixture
def engine():
    return RankingEngine()

def test_case_1_honeypot_rejections():
    """
    Assert Stage 0 drops all three honeypot variants regardless of semantic text.
    """
    candidates = load_fixture("case_01_honeypot_rejection.json")
    for candidate in candidates:
        is_honeypot, reason = HoneypotFilter.is_honeypot(candidate)
        assert is_honeypot is True, f"Failed to catch honeypot: {candidate.candidate_id}"
        assert "Honeypot:" in reason

def test_case_2a_keyword_stuffer_stage1_drop(engine):
    """
    Assert a candidate with 10 AI/ML skills but 'Marketing Manager' title and no text keywords
    is dropped at Stage 1, preventing the keyword stuffing loophole.
    """
    candidate = load_fixture("case_02a_stage1_keyword_stuffer_rejection.json")[0]
    results = engine.score_candidates([candidate], "Looking for an AI engineer to build RAG.")
    
    assert len(results) == 1
    assert results[0]["score"] == 0.0
    assert "filtered during initial structural screening" in results[0]["reasoning"]

def test_case_2b_keyword_stuffer_stage3_suppression(engine):
    """
    Assert a candidate who slips past Stage 1 (has 'AI' in text) but has thin substance
    is suppressed by a low semantic score in Stage 3.
    """
    candidate = load_fixture("case_02b_stage3_semantic_suppression.json")[0]
    results = engine.score_candidates([candidate], "Looking for a seasoned backend engineer to build scalable RAG pipelines.")
    
    assert len(results) == 1
    # Check that they passed Stage 1, but base score should be < 0.6 due to low sem_score
    assert "Semantic Match" in results[0]["reasoning"]
    assert results[0]["score"] < 0.6
def test_case_3_tier_5_promotion(engine):
    """
    Assert a candidate with no target keywords in title/skills but strong semantic history
    ranks highly and receives has_recsys_keyword provenance from their description text.
    """
    candidate = load_fixture("case_03_tier5_promotion.json")[0]
    features = engine.feature_pipeline.process(candidate)
    
    assert features.has_target_title is False
    assert features.has_recsys_keyword is True
    assert any(e.source_type == "CareerHistory Description" for e in features.provenance_graph.get("has_recsys_keyword", []))
    
    results = engine.score_candidates([candidate], "Seeking engineer to build recommendation and ranking systems.")
    assert results[0]["score"] > 0.0

def test_case_4_availability_gating(engine):
    """
    Assert a strong technical match with poor availability signals hits the multiplier floor.
    """
    candidate = load_fixture("case_04_availability_gating.json")[0]
    results = engine.score_candidates([candidate], "JD text")
    
    score = results[0]["score"]
    assert score > 0.05, "Score was improperly zeroed out despite multiplier floor"
    # Ensure they were hit by the penalty (a perfect base score would be heavily reduced)
    assert score < 0.3

def test_case_5_title_protection(engine):
    """
    Assert evidence_coverage accurately reflects the target title provenance entry 
    for a candidate surviving solely on has_target_title.
    """
    candidate = load_fixture("case_05_title_protection.json")[0]
    features = engine.feature_pipeline.process(candidate)
    
    assert features.has_target_title is True
    assert "has_target_title" in features.provenance_graph
    
    results = engine.score_candidates([candidate], "JD text")
    assert results[0]["score"] > 0.0
