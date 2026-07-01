import pptx
from pptx.util import Pt
import re

def replace_text(slide, old_text_prefix, new_text):
    """Replaces text in a shape if the shape's text starts with old_text_prefix."""
    for shape in slide.shapes:
        if hasattr(shape, "text") and shape.text.strip().startswith(old_text_prefix):
            shape.text = new_text
            return True
    return False

def populate_deck(template_path, output_path):
    prs = pptx.Presentation(template_path)
    
    from pptx.util import Inches
    import os

    # Slide 1: Title
    slide_1 = prs.slides[0]
    replace_text(slide_1, "Team Name :", "Team Name: Antigravity")
    replace_text(slide_1, "Problem Statement :", "Problem Statement: Identifying Tier-5 candidates efficiently while defending against keyword-stuffers and structurally fabricated profiles.")
    replace_text(slide_1, "Team Leader Name :", "Team Leader: Admin")

    # Slide 2: Solution Overview
    slide_2 = prs.slides[1]
    replace_text(slide_2, "What is your proposed solution?", 
        "What is your proposed solution?\n"
        "A defensive, 4-stage ranking architecture. We extract structured signals, construct a provenance graph, and run a multi-vector semantic max-pool strictly on verified career roles.\n\n"
        "What differentiates your approach from traditional candidate matching systems?\n"
        "Instead of naive full-resume embedding (which rewards keyword copy-pasting), we encode each career role separately. We also employ a deterministic Stage 0 Honeypot to drop structurally impossible profiles before semantic scoring."
    )

    # Slide 3: JD Understanding & Candidate Evaluation
    slide_3 = prs.slides[2]
    replace_text(slide_3, "What are the key requirements extracted from the JD?",
        "What are the key requirements extracted from the JD?\n"
        "We extract hard signals (target titles, RecSys keywords) and soft semantics. The system maps deterministic signals (leadership months, explicit skills vs ontology-inferred skills) directly to candidate data.\n\n"
        "Which candidate signals are most important for determining relevance?\n"
        "Semantic depth in specific career roles. A candidate who writes 'Led the search ranking team' is ranked higher than one who just keyword-stuffs 'recommendation systems'."
    )

    # Slide 4: Ranking Methodology
    slide_4 = prs.slides[3]
    replace_text(slide_4, "How does your system retrieve, score, and rank candidates?",
        "How does your system retrieve, score, and rank candidates?\n"
        "We encode the JD once, and use BGE-small to encode *each career role separately*. We apply Max-Pooling across roles to prevent score dilution from long, irrelevant job histories.\n\n"
        "What models, algorithms, or heuristics are used?\n"
        "SentenceTransformers (BGE-small) for dense retrieval. To guarantee a <5 minute execution on 100K candidates, we use a deterministic heuristic (recsys keywords > target title > leadership > skills) to strictly cap the semantic pool to the top 5,000 survivors."
    )

    # Slide 5: Explainability & Data Validation
    slide_5 = prs.slides[4]
    replace_text(slide_5, "How are ranking decisions explained?",
        "How are ranking decisions explained?\n"
        "Via ADR 0004 (Provenance Tracking). We map deterministic signals back to the exact substring they originated from, storing the exact text span and source type.\n\n"
        "How do you prevent hallucinations or unsupported justifications?\n"
        "The language model is entirely excluded from the scoring and retrieval loops. Neural operations are restricted to dense vector similarity (cosine similarity), ensuring mathematical determinism."
    )

    # Slide 6: End-to-End Workflow
    slide_6 = prs.slides[5]
    replace_text(slide_6, "What is the complete workflow",
        "What is the complete workflow from JD input to ranked candidate output?\n"
        "1. JD Parsing & Encoding\n"
        "2. Stage 0 (Honeypot): Drops structurally impossible profiles.\n"
        "3. Stage 1 (Fast-Filter): Discards ~45% of candidates, leaving 55,438 survivors for the next stage.\n"
        "4. Stage 1.5 (Shortlist Cap): Deterministically sorts the ~55,000 Stage-1 survivors and selects the top 5,000 for neural scoring.\n"
        "5. Stage 2 (Max-Pooling): Neural similarity scoring on the capped 5,000 candidates.\n"
        "6. Stage 3 (Ranking): Final deterministic sort & CSV generation."
    )
    
    # Slide 7: System Architecture
    slide_7 = prs.slides[6]
    replace_text(slide_7, "System Architecture", "System Architecture")
    img_path = r"C:\Users\Admin\Downloads\Untitled diagram-2026-06-26-114406.png"
    if os.path.exists(img_path):
        # The diagram is vertical/tall, so constrain by height (e.g. 5.5 inches)
        # to ensure it fits perfectly inside the 7.5-inch tall slide boundary.
        # Letting width=None preserves aspect ratio.
        slide_7.shapes.add_picture(img_path, Inches(2), Inches(1.2), height=Inches(5.5))
    
    # Slide 8: Results & Performance
    slide_8 = prs.slides[7]
    replace_text(slide_8, "What results or insights",
        "What results or insights demonstrate ranking quality?\n"
        "Our engine passes all 6 mechanism-level tests in our Golden Dataset:\n"
        "- Case 01 (Logical Honeypots): Deterministically rejects structurally impossible profiles — career duration exceeding stated experience, expert-level skills with zero recorded usage, and overlapping employment dates — before any AI compute is spent.\n"
        "- Case 02a (Stage 1 Keyword-Stuffer Rejection): A candidate listing AI/ML buzzwords only in their skills array, with an unrelated title and career history, never reaches semantic scoring at all.\n"
        "- Case 02b (Stage 3 Semantic Suppression): A candidate who legitimately mentions AI/ML interest in text passes the keyword gate, but is correctly down-ranked once semantic matching reveals their actual work is unrelated.\n"
        "- Case 03 (Tier-5 Promotion): A candidate with zero keyword or title matches is still promoted, because their career history genuinely describes building a ranking/retrieval system.\n"
        "- Case 04 (Availability Gating): Penalizes poor recruiter responsiveness and stale activity, but a hard floor prevents this from erasing a strong technical match.\n"
        "- Case 05 (Title Protection): A candidate surviving Stage 1 on title alone still receives fair evidence credit in scoring.\n\n"
        "How does your solution meet the challenge's runtime and compute constraints?\n"
        "We execute the full 100,000 JSONL candidate pool in 195 seconds (well under the 300s limit). We enforce ADR 0009 (Deterministic Tie-Breaking) via ascending candidate_id sorting to guarantee bit-for-bit reproducibility."
    )

    # Slide 9: Technologies Used
    slide_9 = prs.slides[8]
    replace_text(slide_9, "What technologies, frameworks, and tools",
        "What technologies, frameworks, and tools were used and why were they selected for this solution?\n"
        "- PyTorch & SentenceTransformers (BGE-small): For dense semantic embeddings with strict token truncation (500 chars) to bound CPU latency.\n"
        "- Pydantic: For strict data schema validation.\n"
        "- Docker: Pre-fetching model weights securely during the image build to prevent offline networking failures during judging."
    )

    # Format all text to smaller font to ensure it fits
    for slide in prs.slides:
        for shape in slide.shapes:
            if hasattr(shape, "text_frame"):
                for paragraph in shape.text_frame.paragraphs:
                    for run in paragraph.runs:
                        run.font.size = Pt(14)

    prs.save(output_path)
    print(f"Deck saved to {output_path}")

if __name__ == "__main__":
    populate_deck(
        r"C:\Users\Admin\Downloads\Idea Submission Template _ Redrob.pptx",
        r"C:\Users\Admin\Downloads\Redrob_Submission_Draft_v3.pptx"
    )
