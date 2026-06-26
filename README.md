# AI Recruiter Copilot & Decision Engine

This repository contains the source code for the **Data & AI Challenge** submission. 

Instead of building a generic "Candidate Ranking System" that blindly matches keywords or relies solely on a black-box LLM score, I have built an **AI Recruiter Copilot**. 

## Why This Approach?

Recruiters don't want a "score" of 92. They want a **Decision**. They want to know:
1. **Should I interview them?**
2. **What are the risks?**
3. **What questions should I ask to uncover missing skills?**

This architecture simulates recruiter intelligence by combining a multi-stage retrieval pipeline with strict deterministic rules, a skill knowledge graph, and an AI Self-Validation layer to prevent hallucination.

## Architecture

1. **Recruiter Intelligence Layer**: Evaluates career stability, growth (Junior -> Senior progression), and expands skills using an ontology graph (e.g., `FastAPI` -> `Python` & `REST`).
2. **AI Validation Layer**: Calculates semantic similarity but enforces a **Consistency Check**. If the AI gives a high score to a candidate missing 90% of the hard requirements, the validation layer overrides the hallucination.
3. **Recruiter Decision Engine**: Outputs structured reasoning, strengths, risks, and dynamically generates custom technical interview questions based on the delta between the JD and the candidate.

## Setup & Running

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Run the pipeline (Generates ranked_output.csv)
python main.py
```

## Output Format (`ranked_output.csv`)
- `should_interview`: Boolean decision
- `final_score`: Hybrid metric (Semantic + Rule-based)
- `strengths` & `risks`: Explicit recruiter notes
- `interview_questions`: Auto-generated technical questions targeting candidate weak spots.
