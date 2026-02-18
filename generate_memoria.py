
from fpdf import FPDF
import datetime
import os

class PDF(FPDF):
    def header(self):
        self.set_font('Arial', 'B', 15)
        # Calculate width of title and position
        w = self.get_string_width("Memoria del Proyecto: Melanoma IA") + 6
        self.set_x((210 - w) / 2)
        self.cell(w, 9, 'Memoria del Proyecto: Melanoma IA', 0, 1, 'C')
        self.ln(10)

    def footer(self):
        self.set_y(-15)
        self.set_font('Arial', 'I', 8)
        self.cell(0, 10, 'Página ' + str(self.page_no()) + '/{nb}', 0, 0, 'C')

    def chapter_title(self, num, label):
        self.set_font('Arial', '', 14)
        self.set_fill_color(200, 220, 255)
        self.cell(0, 8, 'Capítulo %d : %s' % (num, label), 0, 1, 'L', 1)
        self.ln(4)

    def chapter_body(self, body):
        self.set_font('Arial', '', 11)
        self.multi_cell(0, 5, body)
        self.ln()

    def subsection_title(self, label):
        self.set_font('Arial', 'B', 12)
        self.cell(0, 6, label, 0, 1, 'L')
        self.ln(2)

    def bullet_point(self, text):
        self.set_font('Arial', '', 11)
        self.cell(10) # Indent
        self.multi_cell(0, 5, chr(149) + " " + text)
        self.ln(1)

def generate_pdf():
    pdf = PDF()
    pdf.alias_nb_pages()
    pdf.add_page()
    
    # Title Page
    pdf.set_font('Arial', 'B', 24)
    pdf.cell(0, 40, '', 0, 1)
    pdf.cell(0, 10, 'Melanoma IA', 0, 1, 'C')
    pdf.set_font('Arial', '', 16)
    pdf.cell(0, 10, 'Sistema Integral de Detección de Melanoma', 0, 1, 'C')
    pdf.cell(0, 10, 'Asistido por Inteligencia Artificial', 0, 1, 'C')
    pdf.ln(30)
    pdf.set_font('Arial', '', 12)
    pdf.cell(0, 10, f'Fecha de Emisión: {datetime.date.today().strftime("%d/%m/%Y")}', 0, 1, 'C')
    pdf.ln(10)
    pdf.cell(0, 10, 'Equipo de Desarrollo Melanoma IA', 0, 1, 'C')
    pdf.set_font('Arial', '', 9)
    pdf.multi_cell(0, 5, 'Frontend: Cristian Garcia Soler (cgs0040@alu.medac.es), Cindy Sulema Villafuerte Burgos (cvb0004@alu.medac.es), Pedro José Castillo de la Chica (pcc0021@alu.medac.es)\nBackend: Rubén Mescua Sanz (rms0029@alu.medac.es), Patricia Cordero Gil (pcg0036@alu.medac.es), Sergio García González (sgg0041@alu.medac.es), Cristina Sánchez Granados (csg0032@alu.medac.es), Héctor Crespo Tinoco (hct0001@alu.medac.es), Cristian Gomez Leal (cgl0032@alu.medac.es)', 0, 'C')
    pdf.ln(10)
    pdf.set_font('Arial', 'I', 10)
    pdf.multi_cell(0, 5, "Este documento detalla el proceso de diseño, desarrollo e implementación de una solución tecnológica para el apoyo al diagnóstico dermatológico.", 0, 'C')
    
    pdf.add_page()
    
    # 1. Introducción
    pdf.chapter_title(1, 'Introducción y Contexto')
    intro_text = (
        "El melanoma es uno de los tipos de cáncer de piel más agresivos, pero con una tasa de supervivencia muy alta si se detecta en sus etapas iniciales. "
        "En el contexto actual, la saturación de los sistemas sanitarios y la dificultad para acceder a especialistas pueden retrasar diagnósticos vitales.\n\n"
        "El proyecto 'Melanoma IA' nace como una respuesta tecnológica a este desafío. Se trata de una aplicación web que utiliza "
        "técnicas avanzadas de Visión por Computadora (Computer Vision) y Aprendizaje Profundo (Deep Learning) para analizar imágenes de lesiones cutáneas. "
        "El sistema no solo clasifica la imagen, sino que integra un 'Motor Clínico' innovador que considera el historial del paciente, ofreciendo una evaluación de riesgo integral.\n\n"
        "La herramienta está diseñada para ser utilizada tanto por personal técnico sanitario como una primera barrera de triaje, agilizando la derivación de pacientes de alto riesgo."
    )
    pdf.chapter_body(intro_text)
    
    # 2. Equipo de Desarrollo
    pdf.chapter_title(2, 'Equipo de Desarrollo')
    pdf.chapter_body("El éxito de este proyecto se basa en la colaboración multidisciplinaria de un equipo de 9 profesionales, estructurado en dos células de trabajo especializadas:")
    
    pdf.subsection_title("Equipo de Backend e Inteligencia Artificial (6 personas)")
    pdf.chapter_body("Este equipo ha sido el responsable del núcleo lógico y computacional del sistema. Sus responsabilidades incluyeron:")
    pdf.chapter_body("Miembros del equipo: Rubén Mescua Sanz (rms0029@alu.medac.es), Patricia Cordero Gil (pcg0036@alu.medac.es), Sergio García González (sgg0041@alu.medac.es), Cristina Sánchez Granados (csg0032@alu.medac.es), Héctor Crespo Tinoco (hct0001@alu.medac.es), Cristian Gomez Leal (cgl0032@alu.medac.es)")
    pdf.bullet_point("Diseño y entrenamiento de la Red Neuronal Convolucional (CNN).")
    pdf.bullet_point("Implementación de la API RESTful con FastAPI.")
    pdf.bullet_point("Modelado y gestión de la base de datos relacional.")
    pdf.bullet_point("Desarrollo del algoritmo 'ClinicalEngine' para la evaluación de riesgos.")
    pdf.bullet_point("Optimización del rendimiento y seguridad del servidor.")

    pdf.subsection_title("Equipo de Frontend y Experiencia de Usuario (3 personas)")
    pdf.chapter_body("Encargados de traducir la complejidad del sistema en una interfaz amigable y accesible. Sus tareas principales fueron:")
    pdf.chapter_body("Miembros del equipo: Cristian Garcia Soler (cgs0040@alu.medac.es), Cindy Sulema Villafuerte Burgos (cvb0004@alu.medac.es), Pedro José Castillo de la Chica (pcc0021@alu.medac.es)")
    pdf.bullet_point("Diseño de interfaces (UI) intuitivas y responsivas.")
    pdf.bullet_point("Implementación de flujos de usuario (Login -> Dashboard -> Resultados).")
    pdf.bullet_point("Integración asíncrona con el Backend mediante JavaScript.")
    pdf.bullet_point("Aseguramiento de la identidad visual corporativa (Logos, paleta de colores).")

    # 3. Objetivos
    pdf.chapter_title(3, 'Objetivos del Proyecto')
    objectives_text = (
        "El propósito fundamental es reducir la mortalidad asociada al melanoma. Para ello, se definieron objetivos técnicos y funcionales precisos:"
    )
    pdf.chapter_body(objectives_text)
    pdf.bullet_point("Desarrollar un modelo de IA capaz de clasificar 8 tipos distintos de lesiones cutáneas con alta precisión.")
    pdf.bullet_point("Crear un sistema híbrido que combine análisis de imagen con datos clínicos (edad, antecedentes) para reducir falsos negativos.")
    pdf.bullet_point("Proporcionar una interfaz web segura donde los usuarios puedan gestionar sus perfiles y visualizar su historial médico.")
    pdf.bullet_point("Implementar un sistema de alertas visuales (Semáforo de Riesgo) que facilite la interpretación rápida de los resultados.")
    pdf.bullet_point("Garantizar la persistencia y trazabilidad de todos los diagnósticos realizados.")

    # 4. Análisis Técnico Detallado: Inteligencia Artificial
    pdf.chapter_title(4, 'Ingeniería de IA y Motor Clínico')
    pdf.chapter_body("El corazón del sistema reside en su capacidad de análisis híbrido.")

    pdf.subsection_title("Modelo de Deep Learning: ResNet18")
    pdf.chapter_body(
        "Se seleccionó la arquitectura ResNet18 (Residual Network de 18 capas) por su excelente equilibrio entre precisión y coste computacional. "
        "El modelo fue adaptado mediante Transfer Learning, modificando la última capa completamente conectada (Fully Connected) para predecir 8 clases específicas:"
    )
    classes = ["Nevus", "Melanoma", "Carcinoma basocelular", "Queratosis benigna", "Queratosis actínica", "Carcinoma escamoso", "Dermatofibroma", "Lesión Vascular"]
    for c in classes:
        pdf.bullet_point(c)
    
    pdf.subsection_title("Preprocesamiento de Imágenes")
    pdf.chapter_body(
        "Antes de ser procesadas por la red, las imágenes pasan por un pipeline de transformación riguroso para garantizar la consistencia:\n"
        "1. Redimensionamiento a 224x224 píxeles.\n"
        "2. Conversión a tensores (BCHW).\n"
        "3. Normalización utilizando la media [0.485, 0.456, 0.406] y desviación estándar [0.229, 0.224, 0.225] del dataset ImageNet."
    )

    pdf.subsection_title("Motor Clínico (ClinicalEngine)")
    pdf.chapter_body(
        "El sistema no confía ciegamente en la imagen. Se ha implementado un algoritmo experto que ajusta la probabilidad base según factores de riesgo:")
    pdf.bullet_point("Detección de Asimetría: Se calcula la diferencia entre la imagen original y sus versiones volteadas (horizontal y vertical).")
    pdf.bullet_point("Factor Edad: Pacientes mayores de 50 años reciben una penalización de riesgo (+0.10).")
    pdf.bullet_point("Historial: Antecedentes familiares de melanoma aumentan significativamente el riesgo (+0.20).")
    pdf.bullet_point("Evolución: Cambios recientes en la lesión añaden una alerta clínica (+0.15).")
    
    pdf.chapter_body("El resultado final clasifica el caso en tres niveles: Alto Riesgo (Derivación inmediata), Riesgo Moderado (Consulta), o Bajo Riesgo (Seguimiento).")

    # 5. Arquitectura de Software y Backend
    pdf.chapter_title(5, 'Arquitectura de Software')
    
    pdf.subsection_title("Tecnologías Backend")
    pdf.bullet_point("FastAPI: Framework asíncrono moderno para la creación de la API.")
    pdf.bullet_point("SQLAlchemy: ORM para la abstracción de la base de datos.")
    pdf.bullet_point("Alembic: Sistema de control de versiones para esquemas de base de datos.")
    pdf.bullet_point("Pydantic: Validación robusta de datos de entrada y salida.")

    pdf.subsection_title("Modelo de Datos")
    pdf.chapter_body("El esquema relacional diseñado soporta la integridad de la información médica:")
    pdf.bullet_point("Users: Almacena credenciales y roles (Admin/User).")
    pdf.bullet_point("Datos (Perfil): Información demográfica y factores de riesgo persistentes.")
    pdf.bullet_point("Cases: Entidad central que agrupa cada análisis realizado.")
    pdf.bullet_point("Images: Registro de las rutas de almacenamiento y metadatos de las imágenes.")
    pdf.bullet_point("InferenceResults: Almacena el JSON completo de la predicción para auditoría futura.")

    # 6. Interfaz de Usuario (Frontend) y Experiencia (UX)
    pdf.chapter_title(6, 'Interfaz de Usuario (Frontend) y Experiencia (UX)')
    pdf.chapter_body(
        "La interfaz de usuario se ha diseñado bajo los principios de simplicidad, profesionalidad y eficacia. "
        "Dado el carácter médico de la aplicación, se ha priorizado una paleta de colores limpia (azules corporativos, blancos y grises suaves) "
        "que transmita confianza y serenidad al usuario."
    )
    
    pdf.subsection_title("6.1. Filosofía de Diseño y Estética")
    pdf.chapter_body(
        "Se ha empleado un diseño 'Mobile-First' y responsivo para asegurar que la herramienta sea utilizable tanto en ordenadores de consulta "
        "como en dispositivos móviles. Elementos clave del diseño incluyen:"
    )
    pdf.bullet_point("Uso de Flexbox y CSS Grid para layouts adaptables.")
    pdf.bullet_point("Tipografías modernas (San Serif) para una legibilidad óptima en diagnósticos técnicos.")
    pdf.bullet_point("Iconografía sutil y logotipos corporativos (MEDAC) integrados en el footer de cada sección.")
    pdf.bullet_point("Cards (Tarjetas) con sombras suaves para jerarquizar la información importante.")

    pdf.subsection_title("6.2. Componentes Críticos del Sistema")
    pdf.chapter_body("El frontend se divide en módulos funcionales bien diferenciados:")
    pdf.bullet_point("Módulo de Acceso (Login/Register): Interfaz segura para la gestión de usuarios.")
    pdf.bullet_point("Gestión de Consentimiento: Pantalla legal que garantiza que el usuario comprende la naturaleza asistencial de la IA.")
    pdf.bullet_point("Dashboard del Técnico: Panel de control con acceso rápido a las funciones principales y estadísticas de uso.")
    pdf.bullet_point("Formulario de Predicción Interactivo: Permite la carga de imágenes con previsualización en tiempo real y la entrada de datos clínicos mediante selectores intuitivos.")
    pdf.bullet_point("Historial Longitudinal: Lista filtrable de casos anteriores para ver la evolución de las lesiones del paciente.")

    pdf.subsection_title("6.3. Interactividad, Feedback y Dinamismo")
    pdf.chapter_body(
        "La experiencia de usuario se ha enriquecido mediante lógica en JavaScript (ES6+) para eliminar tiempos de espera muertos y proporcionar feedback inmediato:"
    )
    pdf.bullet_point("Validación de formularios en tiempo real (antes del envío al servidor).")
    pdf.bullet_point("Carga asíncrona (Fetch API) para procesar imágenes sin refrescar la página, manteniendo el estado de la aplicación.")
    pdf.bullet_point("Barras de probabilidad dinámicas: Representan visualmente el peso que la IA asigna a cada tipo de lesión cutánea.")
    pdf.bullet_point("Sistema de Alertas Semafórico: Uso de colores críticos (Verde: Benigno, Amarillo: Seguimiento, Rojo: Alarma) para que el técnico identifique el riesgo de un vistazo.")
    pdf.bullet_point("Manejo de errores amigable: Mensajes informativos en caso de fallo de red o formato de imagen no compatible.")
    
    pdf.chapter_body(
        "En resumen, el frontend no es solo una capa visual, sino un componente activo que guía al usuario a través del complejo proceso de diagnóstico asistido."
    )

    # 7. Despliegue y Ejecución
    pdf.chapter_title(7, 'Despliegue y Ejecución')
    pdf.chapter_body(
        "El proyecto está configurado para un despliegue sencillo en entornos locales o servidores:")
    pdf.bullet_point("Dependencias gestionadas vía 'requirements.txt'.")
    pdf.bullet_point("Servidor de aplicaciones 'Uvicorn' corriendo en el puerto 8000.")
    pdf.bullet_point("Base de datos SQLite inicializada automáticamente si no existe.")
    pdf.bullet_point("Carpetas de 'uploads' y 'static' autogeneradas para gestión de archivos.")

    # 8. Conclusiones
    pdf.chapter_title(8, 'Conclusiones y Futuro')
    conclusion_text = (
        "El proyecto Melanoma IA ha logrado integrar con éxito tecnologías de vanguardia en un flujo de trabajo médico práctico. "
        "La combinación de la IA con reglas clínicas tradicionales ha demostrado ser una estrategia robusta, minimizando los riesgos inherentes a los modelos de 'caja negra'.\n\n"
        "De cara al futuro, el equipo plantea la integración de modelos de segmentación semántica para delimitar las lesiones con precisión de píxel, "
        "así como la migración a una arquitectura de microservicios para escalar el procesamiento de imágenes en la nube."
    )
    pdf.chapter_body(conclusion_text)

    filename = "Memoria_Proyecto_Melanoma_IA_Extensa.pdf"
    pdf.output(filename, 'F')
    print(f"PDF generado exitosamente: {filename}")

if __name__ == "__main__":
    try:
        generate_pdf()
    except Exception as e:
        print(f"Error generando PDF: {e}")
