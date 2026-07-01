import os
import re
from PyPDF2 import PdfReader
from typing import Optional
from src.models.candidate import Candidate, Profile, CareerHistory, Skill

class PDFParser:
    """
    A heuristic-based PDF to JSON (Candidate model) parser.
    In a real production environment, this would likely be backed by an LLM (like GPT-4o-mini)
    or a specialized NER model to cleanly extract dates and titles. 
    For our CPU-bound pipeline constraint, we use heuristics.
    """
    
    @staticmethod
    def extract_text(pdf_path: str) -> str:
        if not os.path.exists(pdf_path):
            raise FileNotFoundError(f"Cannot find PDF: {pdf_path}")
            
        reader = PdfReader(pdf_path)
        text = ""
        for page in reader.pages:
            extracted = page.extract_text()
            if extracted:
                text += extracted + "\n"
        return text

    @staticmethod
    def parse_to_candidate(pdf_path: str, candidate_id: str) -> Candidate:
        text = PDFParser.extract_text(pdf_path)
        
        # 1. Very basic heuristic extraction for demonstration
        # A real implementation requires heavy NLP.
        text_lower = text.lower()
        
        # Guess years of experience
        yoe = 2.0
        yoe_match = re.search(r'(\d+)\+?\s*years?\s+(?:of\s+)?experience', text_lower)
        if yoe_match:
            yoe = float(yoe_match.group(1))
            
        # Guess current title
        title = "Software Engineer"
        if "data engineer" in text_lower: title = "Data Engineer"
        elif "backend" in text_lower: title = "Backend Engineer"
        elif "machine learning" in text_lower or "ml engineer" in text_lower: title = "Machine Learning Engineer"
            
        # Extract obvious skills
        skills = []
        known_skills = ["python", "java", "go", "c++", "kubernetes", "docker", "fastapi", "react", "aws", "gcp", "azure", "sql"]
        for ks in known_skills:
            if ks in text_lower:
                skills.append(Skill(name=ks, proficiency="intermediate", duration_months=24))
                
        # Create a single career block wrapping all the raw text
        career_history = [
            CareerHistory(
                company="Unknown Parsed Company",
                title=title,
                start_date="2020-01-01",
                end_date=None,
                duration_months=int(yoe * 12) if yoe > 0 else 24,
                is_current=True,
                industry="Software",
                company_size="Unknown",
                description=text[:2000] # Use the raw text as the description so SemanticMatcher can read it
            )
        ]
        
        return Candidate(
            candidate_id=candidate_id,
            profile=Profile(
                anonymized_name=f"Parsed_{candidate_id}",
                headline=title,
                summary=text[:200],
                location="Unknown",
                country="Unknown",
                years_of_experience=yoe,
                current_title=title,
                current_company="Unknown",
                current_company_size="Unknown",
                current_industry="Software"
            ),
            skills=skills,
            career_history=career_history,
            redrob_signals={"notice_period_days": 30, "recruiter_response_rate": 0.8}
        )
