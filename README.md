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

```mermaid
graph TD
    classDef input fill:#2b2b2b,stroke:#00f3ff,stroke-width:2px,color:#fff;
    classDef process fill:#1e1e1e,stroke:#fff,stroke-width:1px,color:#fff;
    classDef drop fill:#3a0000,stroke:#ff0000,stroke-width:1px,color:#ff8888;
    classDef output fill:#003300,stroke:#00ff00,stroke-width:2px,color:#aaffaa;

    JD(["Job Description"]):::input --> BGE_JD["BGE-Small Encoder"]:::process
    Raw(["100,000 Candidates JSONL"]):::input --> Stage1

    subgraph Stage 1: Structural Fast-Filter
        Stage1["Dictionary Pre-Filter Regex"]:::process
        Stage1 -- Reject 45% --> Dropped[("Filtered Pool (Score 0)")]:::drop
        Stage1 -- Accept 55,438 --> Parse["Pydantic Object Validation"]:::process
    end

    Parse --> Stage0
    
    subgraph Stage 0: Honeypot & Features
        Stage0["Extract Target Titles & RecSys Keywords"]:::process
        Stage0 --> Graph["Construct Provenance Graph"]:::process
    end

    Graph --> Cap
    
    subgraph Compute Discipline
        Cap["Sort by Heuristic & Cap at 5,000 Candidates"]:::process
        Cap -- Reject 50k+ --> Dropped
        Cap -- Accept Top 5,000 --> Truncate["Truncate Descriptions to 500 Chars"]:::process
    end

    Truncate --> BGE_Cand["BGE-Small Encoder"]:::process

    subgraph Stage 2: Semantic Max-Pooling
        BGE_JD --> MaxPool["Compute Cosine Similarity per Role"]:::process
        BGE_Cand --> MaxPool
        MaxPool --> Max["Take MAX Similarity Score"]:::process
    end

    Max --> Stage3

    subgraph Stage 3 & 4: Ranking & Validation
        Stage3["Merge Semantic Score with Provenance Graph"]:::process
        Stage3 --> Sort["Deterministic Tie-Break Sort"]:::process
        Sort --> CSV(["ranked_output.csv (Top 100)"]):::output
    end
```

## Setup & Running

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Run the pipeline (Generates ranked_output.csv)
python main.py
```

## Output Format (`ranked_output.csv`)
Strictly adheres to the Hackathon 100-row format requirement:
- `candidate_id`: String (e.g. CAND_0000001)
- `rank`: Integer (1-100)
- `score`: Float (calculated via semantic similarity + hard signal multipliers)
- `reasoning`: Grounded string dynamically generated from ADR 0004 Provenance Graph.
