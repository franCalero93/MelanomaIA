from fpdf import FPDF
import os

def test_pdf():
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", "B", 16)
    pdf.cell(0, 10, "Informe de Diagnostico - Melanoma IA", 0, 1, "C")
    pdf.ln(10)
    
    pdf_content = pdf.output(dest='S')
    
    # Output to file for verification
    if isinstance(pdf_content, str):
        with open("test_report.pdf", "wb") as f:
            f.write(pdf_content.encode('latin-1'))
    else:
        with open("test_report.pdf", "wb") as f:
            f.write(bytes(pdf_content))
    
    print(f"PDF generated: {os.path.getsize('test_report.pdf')} bytes")

if __name__ == "__main__":
    test_pdf()
