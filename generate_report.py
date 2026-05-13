
from fpdf import FPDF
import tempfile
import os
from datetime import datetime, timezone
from zoneinfo import ZoneInfo


class ReportPDF(FPDF):
    def header(self):
        self.set_font('Arial', 'B', 12)
        self.set_fill_color(0, 46, 76)
        self.set_text_color(255, 255, 255)
        self.cell(0, 10, 'MELANOMA IA - INFORME DE DIAGNOSTICO', 0, 1, 'C', fill=True)
        self.ln(5)
        self.set_text_color(0, 0, 0)

    def footer(self):
        self.set_y(-15)
        self.set_font('Arial', 'I', 8)
        self.cell(0, 10, f'Pagina {self.page_no()}/{{nb}}', 0, 0, 'C')
        self.ln(3)
        self.set_font('Arial', 'I', 7)

    def section_title(self, title):
        self.set_font('Arial', 'B', 12)
        self.set_fill_color(200, 220, 255)
        self.cell(0, 8, title, 0, 1, 'L', fill=True)
        self.ln(3)

    def subsection_title(self, title):
        self.set_font('Arial', 'B', 10)
        self.cell(0, 6, title, 0, 1, 'L')
        self.ln(2)

    def info_row(self, label, value):
        self.set_font('Arial', '', 10)
        self.set_font('Arial', 'B', 10)
        self.cell(60, 6, label + ':', 0, 0)
        self.set_font('Arial', '', 10)
        self.cell(0, 6, str(value), 0, 1)


def generate_report(report_data: dict) -> bytes:
    pdf = ReportPDF()
    pdf.alias_nb_pages()
    pdf.add_page()

    fecha_generacion = datetime.now(ZoneInfo("Europe/Madrid")).strftime("%d/%m/%Y %H:%M")
    
    pdf.section_title('1. INFORMACION DEL INFORME')
    pdf.info_row('Fecha de Generacion', fecha_generacion)
    pdf.info_row('ID del Caso', report_data.get('case_id', 'N/A'))
    pdf.ln(5)

    pdf.section_title('2. DATOS DEL PACIENTE')
    pdf.info_row('Edad', report_data.get('edad', 'No proporcionada'))
    pdf.info_row('Profesion', report_data.get('profesion', 'No proporcionada'))
    pdf.info_row('Codigo Postal', report_data.get('codigo_postal', 'No proporcionado'))
    antecedentes = 'Si' if report_data.get('antecedentes') else 'No'
    pdf.info_row('Antecedentes familiares de melanoma', antecedentes)
    pdf.ln(5)

    pdf.section_title('3. DATOS DEL TECNICO')
    pdf.info_row('Tecnico que realizo el diagnostico', report_data.get('technician_email', 'N/A'))
    pdf.ln(5)

    pdf.section_title('4. DATOS CLINICOS DEL ANALISIS')
    pdf.info_row('Fecha del Analisis', report_data.get('analysis_date', 'N/A'))
    
    clinical_factors = report_data.get('clinical_factors', {})
    age_factor = 'Si (>50 anos)' if clinical_factors.get('age_over_50') else 'No'
    pdf.info_row('Factor Edad (>50)', age_factor)
    
    history_factor = 'Si' if clinical_factors.get('family_history') else 'No'
    pdf.info_row('Antecedentes Familiares', history_factor)
    
    


    pdf.section_title('5. RESULTADOS DE LA PREDICCION')
    risk_level = report_data.get('prediction', '')
    risk_color = (0, 168, 156)
    if 'Alto Riesgo' in risk_level:
        risk_color = (192, 57, 43)
    elif 'Riesgo Moderado' in risk_level:
        risk_color = (243, 156, 18)
    
    pdf.set_font('Arial', 'B', 16)
    pdf.set_text_color(*risk_color)
    pdf.cell(0, 10, risk_level, 0, 1, 'C')
    pdf.set_text_color(0, 0, 0)
    pdf.ln(3)
    
    pdf.set_font('Arial', '', 11)
    pdf.info_row('Tipo de Lesion', report_data.get('lesion_type', 'N/A'))
    
    score = report_data.get('risk_score', 0)
    pdf.info_row('Puntuacion de Riesgo', f"{score * 100:.2f}%")
    
    asymmetry_score = report_data.get('asymmetry_score', 0)
    asymmetry_status = 'Detectada' if asymmetry_score > 0.25 else 'No detectada'
    pdf.info_row('Asimetria', asymmetry_status)
    pdf.ln(5)

    pdf.section_title('6. DISTRIBUCION DE PROBABILIDADES')
    pdf.set_font('Arial', '', 9)
    
    header_color = (200, 200, 200)
    pdf.set_fill_color(*header_color)
    pdf.set_font('Arial', 'B', 9)
    pdf.cell(90, 7, 'Tipo de Lesion', 1, 0, 'C', fill=True)
    pdf.cell(30, 7, 'Probabilidad', 1, 0, 'C', fill=True)
    pdf.cell(30, 7, 'Clasificacion', 1, 1, 'C', fill=True)
    
    pdf.set_font('Arial', '', 9)
    probabilities = report_data.get('probabilities', {})
    
    sorted_probs = sorted(probabilities.items(), key=lambda x: x[1], reverse=True)
    
    for lesion_type, prob in sorted_probs:
        is_malignant = 'Maligno' in lesion_type
        if is_malignant and prob >= 20:
            pdf.set_fill_color(255, 230, 230)
        else:
            pdf.set_fill_color(255, 255, 255)
        
        type_label = 'Maligno' if is_malignant else 'Benigno'
        
        pdf.cell(90, 6, lesion_type, 1, 0, 'L', fill=True)
        pdf.cell(30, 6, f'{prob:.2f}%', 1, 0, 'C', fill=True)
        pdf.cell(30, 6, type_label, 1, 1, 'C', fill=True)
    
    pdf.ln(5)

    pdf.section_title('7. RECOMENDACIONES')
    pdf.set_font('Arial', 'B', 11)
    pdf.set_text_color(0, 46, 76)
    action = report_data.get('recommended_action', 'N/A')
    pdf.multi_cell(0, 6, action)
    pdf.set_text_color(0, 0, 0)
    pdf.ln(3)
    
    flags = report_data.get('flags', [])
    if flags:
        pdf.set_font('Arial', 'B', 10)
        pdf.cell(0, 6, 'Alertas:', 0, 1)
        pdf.set_font('Arial', '', 10)
        for flag in flags:
            pdf.cell(5)
            pdf.cell(0, 5, f'- {flag}', 0, 1)
    pdf.ln(5)

    pdf.section_title('8. IMAGEN DE LA LESION')
    image_path = report_data.get('image_path', '')
    processed_img_path = None
    
    if image_path and os.path.exists(image_path.lstrip('/')):
        try:
            from PIL import Image
            img_path = image_path.lstrip('/')
            
            # Convertimos a un formato estándar (JPEG) para asegurar compatibilidad total con PDF
            with Image.open(img_path) as img:
                if img.mode in ("RGBA", "P"):
                    img = img.convert("RGB")
                
                with tempfile.NamedTemporaryFile(suffix='.jpg', delete=False) as tmp_img:
                    processed_img_path = tmp_img.name
                    img.save(processed_img_path, "JPEG", quality=85)
            
            img_width = 80
            pdf.image(processed_img_path, x=65, w=img_width)
            pdf.ln(5)
            pdf.set_font('Arial', 'I', 8)
            pdf.cell(0, 5, f'Imagen: {os.path.basename(img_path)}', 0, 1, 'C')
        except Exception as e:
            pdf.set_font('Arial', 'I', 10)
            pdf.cell(0, 6, f'Error al procesar imagen: {str(e)}', 0, 1, 'C')
    else:
        pdf.set_font('Arial', 'I', 10)
        pdf.cell(0, 6, 'Imagen no disponible', 0, 1, 'C')
    pdf.ln(5)

    if processed_img_path and os.path.exists(processed_img_path):
        try:
            os.unlink(processed_img_path)
        except:
            pass

    pdf.section_title('9. DISCLAIMER')
    pdf.set_font('Arial', 'I', 9)
    disclaimer = (
        "Este informe ha sido generado por un sistema de inteligencia artificial "
        "y tiene caracter informativo y orientativo. Los resultados no deben considerarse "
        "como un diagnostico medico definitivo. Ante cualquier duda o resultado alarmante, "
        "consulte siempre con un profesional sanitario especializado en dermatologia."
    )
    pdf.multi_cell(0, 5, disclaimer)

    with tempfile.NamedTemporaryFile(mode='w', suffix='.pdf', delete=False, encoding='utf-8') as f:
        temp_path = f.name
        pdf.output(temp_path)

    with open(temp_path, 'rb') as f:
        pdf_bytes = f.read()

    os.unlink(temp_path)
    return pdf_bytes
