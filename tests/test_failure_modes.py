import pytest
from src.engine.ranking import RankingEngine
from src.engine.stage0_honeypot import HoneypotFilter
from src.models.candidate import Candidate
from pydantic import ValidationError

@pytest.fixture
def engine():
    return RankingEngine()

def test_missing_required_fields():
    """
    Asserts Pydantic model correctly blocks candidates missing critical schema fields.
    """
    malformed_json = {
        "candidate_id": "CAND_BAD_001",
        # Missing 'profile' entirely
        "career_history": [],
        "education": [],
        "skills": [],
        "redrob_signals": {}
    }
    
    with pytest.raises(ValidationError) as exc_info:
        Candidate(**malformed_json)
        
    assert "profile" in str(exc_info.value)

def test_malformed_date_handling(engine):
    """
    Asserts that malformed dates in redrob_signals (e.g. 'not-a-date') are gracefully ignored
    and do not crash the multiplier decay logic.
    """
    candidate_json = {
        "candidate_id": "CAND_BAD_002",
        "profile": {
            "anonymized_name": "Test",
            "headline": "Dev",
            "summary": "Test",
            "location": "Loc",
            "country": "In",
            "years_of_experience": 2.0,
            "current_title": "Backend Engineer", # Triggers target title
            "current_company": "X",
            "current_company_size": "Y",
            "current_industry": "Z"
        },
        "career_history": [],
        "education": [],
        "skills": [],
        "certifications": [],
        "languages": [],
        "redrob_signals": {
            "last_active_date": "invalid-date-format-here"
        }
    }
    
    candidate = Candidate(**candidate_json)
    
    # Should not crash, should fall back to multiplier=1.0 for decay
    results = engine.score_candidates([candidate], "JD text")
    assert len(results) == 1
    # Check that score is not zeroed out by a crash
    assert results[0]["score"] > 0

def test_empty_career_history_no_crash(engine):
    """
    Asserts that candidates with completely empty career histories are processed safely
    by the semantic matcher (falling back to a default text) rather than throwing index errors.
    """
    candidate_json = {
        "candidate_id": "CAND_BAD_003",
        "profile": {
            "anonymized_name": "Test",
            "headline": "Dev",
            "summary": "Test",
            "location": "Loc",
            "country": "In",
            "years_of_experience": 0.0,
            "current_title": "Software Engineer", 
            "current_company": "X",
            "current_company_size": "Y",
            "current_industry": "Z"
        },
        "career_history": [],
        "education": [],
        "skills": [],
        "certifications": [],
        "languages": [],
        "redrob_signals": {}
    }
    
    candidate = Candidate(**candidate_json)
    
    results = engine.score_candidates([candidate], "JD text")
    assert len(results) == 1
    assert "No detailed career description provided" not in results[0]["reasoning"] # The fallback happens internally, shouldn't crash
