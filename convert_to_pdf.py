import os
import win32com.client

def convert_pptx_to_pdf(pptx_path, pdf_path):
    pptx_path = os.path.abspath(pptx_path)
    pdf_path = os.path.abspath(pdf_path)
    
    powerpoint = win32com.client.Dispatch("Powerpoint.Application")
    try:
        presentation = powerpoint.Presentations.Open(pptx_path, WithWindow=False)
        presentation.SaveAs(pdf_path, 32) # 32 = ppSaveAsPDF
        presentation.Close()
        print(f"Successfully converted {pptx_path} to {pdf_path}")
    except Exception as e:
        print(f"Failed to convert PPTX to PDF: {e}")
    finally:
        powerpoint.Quit()

if __name__ == "__main__":
    convert_pptx_to_pdf(r"C:\Users\Admin\Downloads\Redrob_Submission_Draft_v3.pptx", r"C:\Users\Admin\Downloads\Redrob_Submission_Final_v2.pdf")
