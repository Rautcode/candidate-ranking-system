import pptx
from pptx.util import Pt

def fix_slide_10(pptx_path):
    prs = pptx.Presentation(pptx_path)
    
    # Slide 10 is index 9
    slide_10 = prs.slides[9]
    
    # Find the shape that contains the copy-pasted text
    for shape in slide_10.shapes:
        if hasattr(shape, "text") and "The Code Repository" in shape.text:
            shape.text = (
                "Code Repository:\n"
                "https://github.com/your-username/candidate-ranking-system\n\n"
                "Live Sandbox (Streamlit):\n"
                "https://your-streamlit-app-url.streamlit.app\n\n"
                "Ranked Output:\n"
                "team_gravity.csv (Submitted via portal)"
            )
            # Fix font size
            if hasattr(shape, "text_frame"):
                for paragraph in shape.text_frame.paragraphs:
                    for run in paragraph.runs:
                        run.font.size = Pt(14)
            break
            
    prs.save(pptx_path)
    print("Fixed Slide 10 successfully.")

if __name__ == "__main__":
    fix_slide_10(r"C:\Users\Admin\Downloads\Redrob_Submission_Draft_v3.pptx")
