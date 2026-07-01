import docx
from pathlib import Path

doc_path = r"C:\Users\Admin\Downloads\[PUB] India_runs_data_and_ai_challenge (1)\[PUB] India_runs_data_and_ai_challenge\India_runs_data_and_ai_challenge\submission_spec.docx"
doc = docx.Document(doc_path)
with open(r"C:\Users\Admin\.gemini\antigravity-ide\scratch\candidate-ranking-system\submission_spec.txt", "w", encoding="utf-8") as f:
    for para in doc.paragraphs:
        f.write(para.text + "\n")
