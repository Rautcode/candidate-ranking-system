import csv
import json
import uuid
import random
import os

def generate_data():
    os.makedirs("data", exist_ok=True)
    
    # JD
    jd = {
        "job_id": str(uuid.uuid4()),
        "title": "Senior Backend Engineer",
        "must_have_skills": ["python", "fastapi", "sql", "docker", "aws"],
        "nice_to_have_skills": ["kubernetes", "redis", "ci/cd"],
        "min_years_of_experience": 5.0,
        "domain": "FinTech",
        "responsibilities": "Design and implement scalable REST APIs in Python. Deploy using Docker and AWS."
    }
    
    with open("data/synthetic_jd.json", "w") as f:
        json.dump(jd, f, indent=2)
        
    # Candidates
    candidates = []
    skills_pool = ["python", "java", "c++", "fastapi", "django", "flask", "sql", "nosql", "docker", "kubernetes", "aws", "gcp", "azure", "redis", "ci/cd", "react", "javascript"]
    
    for _ in range(100):
        c_skills = random.sample(skills_pool, k=random.randint(3, 8))
        exp = round(random.uniform(1.0, 10.0), 1)
        
        # Introduce missing values for Failure Testing
        if random.random() < 0.05:
            c_skills = [] # Missing skills
            
        candidates.append({
            "candidate_id": str(uuid.uuid4()),
            "skills": c_skills,
            "years_of_experience": exp,
            "raw_text_summary": f"Software engineer with {exp} years of experience building applications."
        })
        
    # Introduce duplicates
    if candidates:
        candidates.append(candidates[0])
        
    with open("data/synthetic_candidates.csv", "w", newline='') as f:
        writer = csv.DictWriter(f, fieldnames=["candidate_id", "skills", "years_of_experience", "raw_text_summary"])
        writer.writeheader()
        for c in candidates:
            c_copy = c.copy()
            c_copy["skills"] = "|".join(c["skills"])
            writer.writerow(c_copy)
            
    print("Synthetic datasets generated in data/ directory.")

if __name__ == "__main__":
    generate_data()
