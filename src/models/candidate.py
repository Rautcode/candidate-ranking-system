from pydantic import BaseModel, Field, field_validator
from typing import List, Optional
from datetime import datetime

class Skill(BaseModel):
    name: str
    proficiency: str  # e.g., "expert", "advanced", "intermediate", "beginner"
    duration_months: Optional[int] = None

    @field_validator("proficiency", mode="before")
    def lowercase_proficiency(cls, v):
        return v.lower() if isinstance(v, str) else v

class Profile(BaseModel):
    anonymized_name: str
    headline: str
    summary: str
    location: str
    country: str
    years_of_experience: float
    current_title: str
    current_company: str
    current_company_size: str
    current_industry: str

class CareerHistory(BaseModel):
    company: str  
    title: str
    start_date: str  # YYYY-MM-DD
    end_date: Optional[str] = None  # None means present
    duration_months: int
    is_current: bool
    industry: str
    company_size: str
    description: Optional[str] = None

    @field_validator("start_date", "end_date", mode="before")
    def sanitize_dates(cls, v):
        if not v:
            return None
        # Handle YYYY-MM (convert to YYYY-MM-01)
        if len(v) == 7 and "-" in v:
            return f"{v}-01"
        return v

class Candidate(BaseModel):
    candidate_id: str
    profile: Profile
    skills: List[Skill] = Field(default_factory=list)
    career_history: List[CareerHistory] = Field(default_factory=list)
    redrob_signals: dict = Field(default_factory=dict)
