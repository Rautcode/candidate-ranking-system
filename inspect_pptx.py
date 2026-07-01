import collections
import collections.abc
import pptx
from pathlib import Path

def inspect_pptx(file_path):
    prs = pptx.Presentation(file_path)
    print(f"Total Slides: {len(prs.slides)}\n")
    
    for i, slide in enumerate(prs.slides):
        print(f"--- Slide {i+1} ---")
        for j, shape in enumerate(slide.shapes):
            if hasattr(shape, "text") and shape.text.strip():
                print(f"Shape {j} ({shape.name}): {repr(shape.text)}...")
        print()

if __name__ == "__main__":
    inspect_pptx(r"C:\Users\Admin\Downloads\Redrob_Submission_Draft_v3.pptx")
