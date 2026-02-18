# Memoria del Proyecto: Melanoma IA - Versión Extendida

**Sistema Integral de Detección de Melanoma Asistido por Inteligencia Artificial**

**Fecha de Emisión:** 16 de Febrero de 2026  
**Equipo de Desarrollo: Melanoma IA Team** 
*   **Frontend**: Cristian Garcia Soler (cgs0040@alu.medac.es), Cindy Sulema Villafuerte Burgos (cvb0004@alu.medac.es), Pedro José Castillo de la Chica (pcc0021@alu.medac.es)
*   **Backend**: Rubén Mescua Sanz (rms0029@alu.medac.es), Patricia Cordero Gil (pcg0036@alu.medac.es), Sergio García González (sgg0041@alu.medac.es), Cristina Sánchez Granados (csg0032@alu.medac.es), Héctor Crespo Tinoco (hct0001@alu.medac.es), Cristian Gomez Leal (cgl0032@alu.medac.es)

---

## 1. Introducción y Contexto

El melanoma es uno de los tipos de cáncer de piel más agresivos, responsable de la mayoría de las muertes relacionadas con enfermedades dermatológicas. Sin embargo, su tasa de supervivencia es extremadamente alta si se detecta en sus etapas iniciales. En el contexto sanitario actual, la saturación de los sistemas de salud y la dificultad para acceder a especialistas pueden retrasar diagnósticos vitales.

El proyecto **'Melanoma IA'** nace como una respuesta tecnológica directa a este desafío. Se trata de una aplicación web de última generación que utiliza técnicas avanzadas de **Visión por Computadora (Computer Vision)** y **Aprendizaje Profundo (Deep Learning)** para analizar imágenes de lesiones cutáneas.

A diferencia de otros sistemas que solo clasifican la imagen, nuestra solución integra un **'Motor Clínico'** innovador. Este componente no solo "ve", sino que "piensa" como un médico, considerando el historial del paciente, su edad y la evolución de la lesión, ofreciendo así una evaluación de riesgo integral y personalizada.

La herramienta está diseñada para ser utilizada tanto por personal técnico sanitario como una primera barrera de triaje eficiente, agilizando la derivación de pacientes de alto riesgo a los especialistas correspondientes.

---

## 2. Equipo de Desarrollo

El éxito de este proyecto se basa en la colaboración multidisciplinaria de un equipo de **9 profesionales**, estructurado en dos células de trabajo especializadas y altamente coordinadas:

### Equipo de Backend e Inteligencia Artificial (6 personas)
Este equipo ha sido el responsable del núcleo lógico y computacional del sistema. Sus responsabilidades clave incluyeron:
**Miembros del equipo:** rms0029@alu.medac.es, pcg0036@alu.medac.es, sgg0041@alu.medac.es, cgl0032@alu.medac.es, hct0001@alu.medac.es, csg0032@alu.medac.es

*   **Diseño y entrenamiento de la Red Neuronal Convolucional (CNN)**: Ajuste fino de modelos pre-entrenados para la tarea específica de clasificación de lesiones.
*   **Implementación de la API RESTful con FastAPI**: Creación de endpoints robustos y seguros para la interacción cliente-servidor.
*   **Modelado de Base de Datos**: Diseño de un esquema relacional eficiente utilizando SQLAlchemy.
*   **Desarrollo del algoritmo 'ClinicalEngine'**: Programación de la lógica experta para la evaluación combinada de riesgos.
*   **Optimización del rendimiento**: Aseguramiento de tiempos de respuesta rápidos y bajo consumo de recursos.

### Equipo de Frontend y Experiencia de Usuario (3 personas)
Encargados de traducir la complejidad del sistema en una interfaz amigable y accesible. Sus tareas principales fueron:
**Miembros del equipo:** cgs0040@alu.medac.es, cvb0004@alu.medac.es, pcc0021@alu.medac.es

*   **Diseño de Interfaces (UI)**: Creación de pantallas intuitivas, limpias y responsivas.
*   **Implementación de Flujos de Usuario**: Optimización del recorrido desde el Login, pasando por el Consentimiento, hasta el Dashboard de Resultados.
*   **Integración Asíncrona**: Uso de JavaScript moderno para una comunicación fluida con el Backend sin recargas innecesarias.
*   **Identidad Visual**: Aseguramiento de la coherencia estética corporativa (Logos, paleta de colores MEDAC).

---

## 3. Objetivos del Proyecto

El propósito fundamental es reducir la mortalidad asociada al melanoma mediante la detección temprana. Para ello, se definieron objetivos técnicos y funcionales precisos:

1.  **Modelo de IA de Alta Precisión**: Desarrollar un modelo capaz de clasificar con exactitud **8 tipos distintos de lesiones cutáneas** (Melanoma, Nevus, Carcinoma, etc.).
2.  **Sistema Híbrido de Diagnóstico**: Crear un algoritmo que combine el análisis de imagen con datos clínicos (edad, antecedentes) para reducir drásticamente los falsos negativos.
3.  **Interfaz Web Segura y Accesible**: Proporcionar una plataforma donde los usuarios puedan gestionar sus perfiles y visualizar su historial médico de forma privada.
4.  **Visualización Intuitiva de Riesgos**: Implementar un sistema de alertas visuales (Semáforo de Riesgo) que facilite la interpretación rápida y clara de los resultados.
5.  **Trazabilidad**: Garantizar la persistencia de todos los diagnósticos realizados para un seguimiento longitudinal del paciente.

---

## 4. Ingeniería de IA y Motor Clínico

El corazón del sistema reside en su capacidad de análisis híbrido, combinando la potencia de los datos masivos con reglas médicas establecidas.

### Modelo de Deep Learning: ResNet18
Se seleccionó la arquitectura **ResNet18 (Residual Network de 18 capas)** por su excelente equilibrio entre precisión y coste computacional. El modelo fue adaptado mediante técnicas de **Transfer Learning**, modificando la última capa completamente conectada (Fully Connected) para predecir las 8 clases específicas del problema:
*   Nevus
*   Melanoma
*   Carcinoma basocelular
*   Queratosis benigna
*   Queratosis actínica
*   Carcinoma escamoso
*   Dermatofibroma
*   Lesión Vascular

### Preprocesamiento de Imágenes
Antes de ser procesadas por la red neuronal, las imágenes pasan por un pipeline de transformación riguroso para garantizar la consistencia de los datos:
1.  **Redimensionamiento**: Ajuste a **224x224 píxeles**.
2.  **Conversión a Tensores**: Transformación de la imagen a formato numérico (BCHW) compatible con PyTorch.
3.  **Normalización**: Estandarización de los valores de píxel utilizando la media `[0.485, 0.456, 0.406]` y desviación estándar `[0.229, 0.224, 0.225]` del dataset ImageNet.

### Motor Clínico (ClinicalEngine)
El sistema no confía ciegamente en la imagen. Se ha implementado un algoritmo experto que ajusta la probabilidad base de malignidad según factores de riesgo clínicos:
*   **Detección de Asimetría**: Se calcula matemáticamente la diferencia entre la imagen original y sus versiones volteadas (horizontal y vertical). Una alta asimetría es un indicador de riesgo.
*   **Factor Edad**: Pacientes mayores de **50 años** reciben una penalización de riesgo adicional (+0.10).
*   **Historial Familiar**: Antecedentes de melanoma en la familia aumentan significativamente el riesgo calculado (+0.20).
*   **Evolución Reciente**: Si el paciente reporta cambios recientes en la lesión (tamaño, color, forma), se añade una alerta clínica (+0.15).

El resultado final clasifica el caso en tres niveles de acción:
*   **Alto Riesgo**: Requiere derivación inmediata a Dermatología.
*   **Riesgo Moderado**: Se recomienda consultar a un especialista.
*   **Bajo Riesgo**: Seguimiento rutinario.

---

## 5. Arquitectura de Software

El sistema opera bajo una arquitectura monolítica modular, diseñada para ser robusta y fácil de mantener.

### Tecnologías Backend
*   **FastAPI**: Framework asíncrono moderno para la creación de la API, ofreciendo alto rendimiento y validación automática.
*   **SQLAlchemy**: ORM potente para la abstracción y gestión de la base de datos relacional.
*   **Alembic**: Sistema de control de versiones para esquemas de base de datos, facilitando las migraciones.
*   **Pydantic**: Biblioteca para una validación de datos robusta y tipada en las entradas y salidas de la API.

### Modelo de Datos
El esquema relacional diseñado soporta la integridad de la información médica a través de las siguientes entidades:
*   **Users**: Almacena credenciales seguras y roles de acceso.
*   **Datos (Perfil)**: Información demográfica y factores de riesgo persistentes del usuario.
*   **Cases**: Entidad central que agrupa cada análisis realizado, con su estado y fecha.
*   **Images**: Registro de las rutas de almacenamiento físico y metadatos de las imágenes.
*   **InferenceResults**: Almacenamiento del JSON completo de la predicción, permitiendo auditorías futuras detalladas.

---

## 6. Interfaz de Usuario (Frontend) y Experiencia (UX)

La interfaz de usuario del proyecto **Melanoma IA** no se ha concebido como una simple capa estética, sino como una herramienta de trabajo ergonómica y funcional. Se ha diseñado bajo los principios de simplicidad, profesionalidad y eficacia, elementos clave en cualquier software de ámbito sanitario.

### 6.1. Filosofía de Diseño y Estética
Para transmitir confianza y serenidad, se ha optado por una paleta de colores basada en azules corporativos (MEDAC), blancos puros y grises suaves. El diseño es **Totalmente Responsivo (Responsive Design)**, permitiendo que la aplicación se adapte perfectamente a:
*   Ordenadores de sobremesa en entornos de consulta.
*   Tablets para uso en movimiento dentro de clínicas.
*   Smartphones para consultas rápidas o captura de imágenes en campo.

**Elementos visuales clave:**
*   **Diseño basado en Tarjetas (Cards)**: Para organizar la información de diagnósticos de forma clara y jerárquica.
*   **Tipografía San Serif**: Elegida específicamente por su alta legibilidad en pantallas digitales.
*   **Sombras y Elevaciones**: Uso sutil de sombras para guiar la atención del técnico hacia los elementos interactivos.

### 6.2. Componentes Críticos del Sistema
El frontend está estructurado en módulos independientes que garantizan un flujo de usuario lógico:
1.  **Módulo de Acceso Seguro**: Gestión de perfiles de usuario y protección de datos mediante formularios validados.
2.  **Gestión de Consentimiento**: Una pantalla legal intermitente que asegura el cumplimiento normativo antes de cada análisis.
3.  **Dashboard del Técnico**: Un centro de control que ofrece una vista panorámica de la actividad del usuario y acceso inmediato a las herramientas de diagnóstico.
4.  **Formulario de Diagnóstico Inteligente**: Incluye una zona de *Drag & Drop* para imágenes, previsualización instantánea y selectores ergonómicos para los datos clínicos (edad, antecedentes, etc.).
5.  **Historial Longitudinal**: Permite filtrar y buscar casos anteriores, facilitando el seguimiento temporal de las lesiones cutáneas.

### 6.3. Interactividad y Feedback Dinámico (JavaScript)
La experiencia de usuario ha sido potenciada mediante lógica personalizada en JavaScript (Vanilla JS), sin dependencia de pesadas librerías externas, lo que garantiza una velocidad de carga óptima:
*   **Comunicación Asíncrona (AJAX/Fetch)**: Los datos se envían al servidor y los resultados se reciben en segundo plano, evitando refrescos de página molestos y manteniendo el foco del técnico.
*   **Visualización de Probabilidades**: Los resultados de la IA se muestran mediante barras de progreso dinámicas que indican visualmente el peso de cada una de las 8 categorías detectadas.
*   **Sistema de Alertas Semafórico**: Implementación de una lógica de colores para la interpretación rápida del riesgo:
    *   🟢 **Verde (Bajo Riesgo)**: Seguimiento rutinario.
    *   🟡 **Amarillo (Riesgo Moderado)**: Recomendación de consulta con especialista.
    *   🔴 **Rojo (Alto Riesgo)**: Alerta de derivación urgente a Dermatología.
*   **Validación Proactiva**: El sistema impide el envío de imágenes en formatos no permitidos o formularios incompletos, ahorrando tiempo y errores de servidor.

---

## 7. Despliegue y Ejecución

El proyecto está configurado para un despliegue sencillo y reproducible en entornos locales o servidores de producción básicos:
*   Gestión de dependencias precisa a través de `requirements.txt`.
*   Servidor de aplicaciones **'Uvicorn'** de alto rendimiento.
*   Base de datos **SQLite** liviana, inicializada automáticamente.
*   Gestión automática de carpetas de almacenamiento (`uploads`, `static`).

---

## 8. Conclusiones y Futuro

El proyecto **Melanoma IA** ha logrado integrar con éxito tecnologías de vanguardia en un flujo de trabajo médico práctico y accesible. La combinación de la Inteligencia Artificial con reglas clínicas tradicionales ha demostrado ser una estrategia robusta, minimizando los riesgos inherentes a los modelos de "caja negra" puros.

### Próximos Pasos
De cara al futuro, el equipo de desarrollo plantea las siguientes evoluciones:
*   Integración de modelos de **segmentación semántica** para delimitar las lesiones con precisión de píxel.
*   Migración a una arquitectura de **microservicios** para escalar el procesamiento de imágenes en la nube de forma independiente.
*   Desarrollo de una **aplicación móvil nativa** para facilitar la captura de imágenes directamente desde el dispositivo del usuario.

---
**Nota:** Este documento es una memoria técnica y funcional del proyecto. Para detalles de código específicos, referirse al repositorio del proyecto.
