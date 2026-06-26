import pandas as pd
import json
import os

def run_profiler(csv_path: str, output_dir: str):
    print(f"Profiling dataset: {csv_path}")
    df = pd.read_csv(csv_path)
    
    os.makedirs(output_dir, exist_ok=True)
    
    # 1. Missing Values
    missing = df.isnull().sum()
    missing.to_csv(os.path.join(output_dir, "missing_values.csv"))
    
    # 2. Duplicates
    duplicates = df[df.duplicated(subset=['candidate_id'], keep=False)]
    duplicates.to_csv(os.path.join(output_dir, "duplicates.csv"), index=False)
    
    # 3. Summary Stats
    summary = {
        "total_records": len(df),
        "total_duplicates": len(duplicates),
        "avg_experience": float(df['years_of_experience'].mean()) if 'years_of_experience' in df else 0.0,
        "max_experience": float(df['years_of_experience'].max()) if 'years_of_experience' in df else 0.0,
        "missing_skills_count": int(df['skills'].isnull().sum())
    }
    
    with open(os.path.join(output_dir, "dataset_summary.json"), "w") as f:
        json.dump(summary, f, indent=2)
        
    print(f"Profiling complete. Artifacts saved to {output_dir}/")

if __name__ == "__main__":
    run_profiler("data/synthetic_candidates.csv", "profiling")
