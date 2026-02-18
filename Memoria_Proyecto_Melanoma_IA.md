# Memoria del Proyecto: Melanoma IA

**Sistema de Detección de Melanoma Asistido por Inteligencia Artificial**

**Fecha:** 16 de Febrero de 2026  
**Autor:** Equipo Melanoma IA

---

## 1. Introducción

El proyecto **Melanoma IA** es una solución tecnológica avanzada diseñada para asistir en la detección temprana del melanoma y otras lesiones cutáneas. Utilizando algoritmos de Inteligencia Artificial (Deep Learning) y un motor clínico basado en reglas, el sistema analiza imágenes dermatoscópicas proporcionadas por el usuario y evalúa el nivel de riesgo de malignidad.

Esta herramienta no sustituye el diagnóstico médico profesional, sino que actúa como un sistema de triaje y apoyo a la decisión, identificando casos sospechosos que requieren atención urgente y proporcionando una segunda opinión basada en datos objetivos.

## 2. Equipo de Desarrollo

El desarrollo de este proyecto ha sido posible gracias a la colaboración de un equipo especializado de 9 personas, distribuido en dos áreas principales:

*   **Equipo de Frontend (3 personas)**: Encargados del diseño de la interfaz de usuario (UI), la experiencia de usuario (UX) y la implementación de la lógica del lado del cliente para garantizar una interacción fluida y accesible.
*   **Equipo de Backend e IA (6 personas)**: Dedicados a la arquitectura del servidor, el desarrollo de la API REST, la gestión de la base de datos y, crucialmente, la implementación, entrenamiento e integración del modelo de Inteligencia Artificial y el motor clínico.

## 3. Objetivos del Proyecto

El objetivo principal es reducir la mortalidad por melanoma mediante la facilitación de una detección precoz. Para lograrlo, se han establecido los siguientes objetivos específicos:

1.  **Modelo de Clasificación Robusto**: Implementar una red neuronal capaz de distinguir entre 8 tipos de lesiones cutáneas (Melanoma, Nevus, Carcinoma Basocelular, Queratosis, entre otros).
2.  **Interfaz Accesible**: Crear una aplicación web intuitiva que permita a cualquier usuario subir una imagen y recibir una evaluación inmediata sin necesidad de conocimientos técnicos avanzados.
3.  **Análisis Integral**: Desarrollo de un "Motor Clínico" que integre la probabilidad visual del modelo de IA con factores de riesgo demográficos y clínicos (edad, antecedentes, regla ABCD).
4.  **Gestión de Datos**: Implementar un sistema seguro para el almacenamiento de perfiles de usuario, historiales de casos e imágenes médicas.

## 3. Stack Tecnológico

El proyecto se ha construido utilizando un stack tecnológico moderno, eficiente y escalable:

### Backend (Lógica y API)
-   **Python 3.10+**: Lenguaje de programación principal, elegido por su dominio en el campo de la Inteligencia Artificial.
-   **FastAPI**: Framework de alto rendimiento para la construcción de APIs RESTful.
-   **Uvicorn**: Servidor ASGI ligero para ejecutar la aplicación.
-   **SQLAlchemy**: ORM (Object-Relational Mapping) para la interacción con la base de datos.
-   **Alembic**: Herramienta para la gestión de migraciones de base de datos.

### Frontend (Interfaz de Usuario)
-   **HTML5 & CSS3**: Estructura semántica y diseño visual responsivo y moderno.
-   **Jinja2**: Motor de plantillas para renderizar contenido dinámico directamente desde el servidor.
-   **JavaScript (Vanilla)**: Lógica del lado del cliente para manejo de formularios, previsualización de imágenes y comunicación asíncrona (Fetch API) con el backend.

### Inteligencia Artificial
-   **PyTorch**: Framework de Deep Learning utilizado para cargar y ejecutar el modelo.
-   **Torchvision**: Biblioteca de visión por computadora que proporciona la arquitectura **ResNet18**.
-   **Pillow (PIL)**: Librería para la manipulación y preprocesamiento de imágenes.

### Base de Datos
-   **SQLite**: Base de datos relacional ligera utilizada para el desarrollo y prototipado local.

## 4. Arquitectura del Sistema

La aplicación sigue una arquitectura monolítica modular, diseñada para separar responsabilidades de manera clara:

1.  **Capa de Presentación**: Archivos estáticos y plantillas HTML servidas por FastAPI. Interactúa con el usuario final.
2.  **Capa de Servicio (API)**: Endpoints definidos en `app.py` que reciben las peticiones, validan los datos (usando Pydantic) y orquestan la lógica de negocio.
3.  **Capa de Lógica de Negocio (Domain)**:
    -   **Modelo IA**: Inferencia sobre la imagen mediante ResNet18.
    -   **ClinicalEngine**: Módulo experto que combina la salida de la IA con reglas heurísticas médicas.
4.  **Capa de Datos (Persistencia)**: Modelos de SQLAlchemy (`models.py`) que mapean las entidades a tablas en la base de datos SQLite.

## 5. Proceso de Desarrollo e Implementación

El proyecto se ha realizado siguiendo una metodología iterativa dividida en fases:

### Fase 1: Configuración y Modelado de Datos
Se estableció el entorno virtual y se diseñó el esquema de base de datos relacional.
-   **Entidades principales**:
    -   `User`: Gestión de identidad y autenticación.
    -   `Datos` (Perfil): Información clínica persistente (edad, antecedentes, profesión).
    -   `Case`: Representa una instancia de análisis (una imagen subida y su resultado).
    -   `Image`: Referencia al archivo físico almacenado en el servidor.
    -   `InferenceResult`: Almacenamiento JSON de los resultados probabilísticos y detalles del análisis.

### Fase 2: Integración del Modelo de IA
Se integró el modelo de clasificación de imágenes **ResNet18**, previamente entrenado con el dataset ISIC (20,000 imágenes).
-   Se implementó un pipeline de preprocesamiento (`transforms`) para normalizar las imágenes de entrada (redimensionamiento a 224x224, normalización de media y desviación estándar).
-   Se configuró la carga del modelo (`bcn20000_model_8classes.pth`) al inicio de la aplicación para optimizar los tiempos de respuesta.

### Fase 3: Desarrollo del Motor Clínico (Clinical Engine)
Para aumentar la precisión diagnóstica, se creó la clase `ClinicalEngine` en `app.py`. Este componente:
1.  Recibe las probabilidades base del modelo de IA.
2.  Calcula métricas de asimetría en la imagen.
3.  Aplica penalizaciones o aumentos de riesgo basados en datos del paciente:
    -   **Edad > 50**: Aumenta el factor de riesgo.
    -   **Antecedentes familiares**: Factor de riesgo significativo.
    -   **Cambios recientes**: Indicador de alarma.
4.  Genera una clasificación final ("Bajo Riesgo", "Riesgo Moderado", "Alto Riesgo") y recomendaciones de acción concretas.

### Fase 4: Desarrollo de la API REST
Se implementaron los endpoints necesarios para la funcionalidad completa:
-   `POST /predict`: El núcleo del sistema. Recibe la imagen y datos del formulario, guarda el archivo, ejecuta la inferencia, guarda el caso en la base de datos y devuelve el resultado.
-   `GET /predictions`: Permite al usuario consultar su historial de análisis pasados.
-   `POST /profile`: Gestión del perfil clínico del usuario.

### Fase 5: Interfaz de Usuario y Experiencia (UX)
Se diseñó un frontend limpio y profesional:
-   **Dashboard**: Panel principal con acceso rápido a "Nuevo Análisis" e "Historial".
-   **Visualización de Resultados**: Gráficos de barras para mostrar las probabilidades de cada clase y alertas de colores (Verde/Rojo) para indicar visualmente el nivel de riesgo.
-   **Feedback Inmediato**: Mensajes claros sobre los pasos a seguir (e.g., "Derivación a Dermatología").

## 6. Conclusiones y Futuro

El proyecto **Melanoma IA** demuestra con éxito cómo la inteligencia artificial puede integrarse en flujos de trabajo médicos para mejorar la prevención y detección de enfermedades. La combinación del análisis de imagen con datos clínicos estructurados ha demostrado ser una estrategia eficaz para reducir falsos negativos en poblaciones de riesgo.

### Próximos Pasos
Para futuras versiones del sistema, se plantean las siguientes mejoras:
-   **Seguridad**: Implementación de autenticación basada en tokens (JWT) y encriptación de datos sensibles.
-   **Escalabilidad**: Migración de SQLite a PostgreSQL y despliegue del modelo en un servidor de inferencia dedicado (TorchServe).
-   **Mejora del Modelo**: Re-entrenamiento con datasets más amplios y diversos para mejorar la generalización.
-   **Segmentación**: Implementación de modelos de segmentación (U-Net) para delimitar la lesión y analizar bordes con mayor precisión matemática.
