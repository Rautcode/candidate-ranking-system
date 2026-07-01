import streamlit as st
import json
from pydantic import ValidationError
import pandas as pd
from src.engine.ranking import RankingEngine
from src.models.candidate import Candidate

st.set_page_config(page_title="AI Recruiter Sandbox", layout="wide")

@st.cache_resource
def load_engine():
    return RankingEngine()

engine = load_engine()

st.title("AI Recruiter Sandbox")
st.markdown("Minimal interactive UI to evaluate Stage 0-4 AI ranking.")

st.sidebar.header("Job Description")
default_jd = "Seeking engineer to build recommendation and ranking systems."
jd_text = st.sidebar.text_area("JD Text", value=default_jd, height=150)

st.subheader("Input Candidates (JSON)")
json_input = st.text_area(
    "Paste the raw candidates JSON array (e.g., contents of case_03_tier5_promotion.json) here:",
    value='{\n  "candidates": [\n    \n  ]\n}',
    height=200
)

if st.button("Rank Candidates", type="primary"):
    with st.spinner("Executing Ranking Engine..."):
        try:
            data = json.loads(json_input)
            raw_candidates = data.get("candidates", [])
            if not raw_candidates:
                st.warning("No candidates found in the JSON array.")
                st.stop()
                
            candidates = []
            for c in raw_candidates:
                candidates.append(Candidate(**c))
                
        except json.JSONDecodeError:
            st.error("Invalid JSON format. Please check the syntax.")
            st.stop()
        except ValidationError as e:
            st.error("Schema Validation Error: The provided JSON does not match the strict Candidate schema constraints.")
            st.code(str(e))
            st.stop()
        except Exception as e:
            st.error(f"Unexpected error parsing input: {e}")
            st.stop()
            
        results = engine.score_candidates(candidates, jd_text)
        
        st.subheader("Leaderboard")
        if not results:
            st.info("No candidates passed the pipeline.")
        else:
            df = pd.DataFrame(results)
            display_df = df[["candidate_id", "score", "reasoning"]].copy()
            display_df["evidence_items"] = df["evidence"].apply(len)
            st.dataframe(display_df, use_container_width=True)
            
            st.subheader("Deep Dive: Top Candidate")
            top = results[0]
            st.markdown(f"**Candidate ID:** {top['candidate_id']}")
            st.markdown(f"**Score:** {top['score']:.4f}")
            st.markdown(f"**Reasoning:** {top['reasoning']}")
            
            with st.expander("Provenance Trace (Evidence Chain)"):
                st.json(top["evidence"])
