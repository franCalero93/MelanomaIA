# Documentación del Proyecto: Aplicación Móvil (Android) - Melanoma IA

Esta documentación describe en detalle la estructura, arquitectura, funcionalidades e integraciones de la aplicación móvil nativa **Melanoma IA**, diseñada para la detección y triaje de lesiones de piel asistida por Inteligencia Artificial.

---

## 👥 1. Equipo de Desarrollo (Mobile)
El diseño, la arquitectura y el desarrollo completo del cliente móvil han sido realizados por:
*   **Francisco Calero** — Desarrollador de Software
*   **Christian Flor** — Desarrollador de Software
*   **Paula Navarro Núñez** — Desarrolladora de Software

---

## 🛠️ 2. Especificaciones Técnicas y Stack Tecnológico
La aplicación se construyó con tecnologías y frameworks modernos para Android con el fin de garantizar robustez, rendimiento fluido y una interfaz de usuario premium:

*   **Lenguaje de Programación:** Kotlin (1.9+)
*   **Diseño de Interfaz:** Jetpack Compose con Material Design 3 (Soporte nativo para temas claros y oscuros).
*   **Gestión de Hilos y Asincronía:** Kotlin Coroutines & Flow (StateFlow para reactividad).
*   **Arquitectura:** Clean Architecture + MVVM (Model-View-ViewModel).
*   **Inyección de Dependencias:** Dagger Hilt.
*   **Conexión a Red (REST API):** Retrofit 2 y OkHttp 4 (con interceptores personalizados).
*   **Carga de Imágenes Remotas:** Coil (Image Loader asíncrono y optimizado).
*   **Persistencia de Sesión:** Android SharedPreferences (a través de `TokenManager` inyectable).
*   **Descargas del Sistema:** Android `DownloadManager` nativo para la exportación de reportes PDF médicos.

---

## 📐 3. Arquitectura del Software (Clean Architecture)
El código de la aplicación está estrictamente separado en módulos y capas, siguiendo las directrices de **Clean Architecture**, lo que asegura que las reglas de negocio permanezcan aisladas de detalles del framework o librerías externas.

La estructura del paquete `com.melanoma.app` es la siguiente:

### 📁 Capa Core (`com.melanoma.app.core`)
Contiene los módulos compartidos por toda la aplicación, utilidades generales y la lógica de infraestructura:
*   **`network/AuthInterceptor.kt`:** Un interceptor de OkHttp que captura todas las peticiones salientes hacia la API y añade automáticamente la cabecera `Authorization: Bearer <token>` si el usuario ya está autenticado. Esto asegura una comunicación transparente y segura.
*   **`utils/TokenManager.kt`:** Centraliza el almacenamiento persistente y seguro del token de sesión JWT y el ID de usuario mediante las preferencias compartidas del dispositivo (`SharedPreferences`).
*   **`utils/UriUtils.kt`:** Utilidad que convierte URIs de fotos seleccionadas en la galería en objetos `File` temporales compatibles con las peticiones `Multipart` de Retrofit.
*   **`utils/Constants.kt`:** Almacena constantes del sistema (ej. URL del servidor backend).

### 📁 Capa de Presentación (`com.melanoma.app.presentation`)
Es la capa encargada de interactuar con el usuario final, conteniendo la UI y los controladores de estado:
*   **`theme/`:** Define el sistema de diseño visual de la app: paletas de colores (azules oscuros corporativos, tonos neutros y colores de alerta), tipografía e implementación de estilos en Jetpack Compose.
*   **`viewmodel/`:**
    *   **`AuthViewModel.kt`:** Gestiona el estado de autenticación (Inicio de sesión, registro de nuevos usuarios, cierre de sesión y comprobación de tokens).
    *   **`DiagnosticViewModel.kt`:** Orquesta la preparación, subida de la imagen del lunar y recepción del resultado del diagnóstico de la IA.
    *   **`HistoryViewModel.kt`:** Expone los datos reactivos del historial de predicciones y provee capacidades de filtrado y búsqueda.
    *   **`ProfileViewModel.kt`:** Maneja los datos del perfil clínico del usuario (edad, antecedentes, profesión, código postal) y las llamadas para actualizar el peso.
*   **`view/MainActivity.kt`:** Es el punto de entrada de la interfaz. Implementa un sistema de navegación basado en estados mediante un `enum class AppScreen` y aloja todos los componentes visuales (`Composables`) de la aplicación.

### 📁 Capa de Dominio (`com.melanoma.app.domain`)
Contiene las reglas de negocio puras, totalmente independientes del framework de Android y de librerías de red:
*   **`model/`:** Define los modelos de datos puros que usa la lógica empresarial (`DiagnosisHistory`, `PredictionResult`, `UserProfile`, `ClinicalScreening`, `User`).
*   **`repository/MelanomaRepository.kt`:** Define la interfaz del repositorio, declarando los contratos de datos que la capa de presentación requiere.
*   **`usecase/`:**
    *   **`PredictMelanomaUseCase.kt`:** Caso de uso que encapsula la validación y ejecución de un diagnóstico de melanoma.
    *   **`GetHistoryUseCase.kt`:** Caso de uso para obtener el historial filtrado.

### 📁 Capa de Datos (`com.melanoma.app.data`)
Implementa las interfaces definidas en la capa de dominio y maneja las fuentes de datos (red/API):
*   **`remote/ApiService.kt`:** Define la interfaz de Retrofit con todos los endpoints expuestos por la API REST del backend:
    *   `POST /login` y `POST /register` para autenticación.
    *   `POST /predict` (Multipart) para enviar la imagen del lunar junto con los datos clínicos asociados (edad, antecedentes, cambios recientes).
    *   `GET /profile` y `POST /profile` para lectura y escritura de metadatos clínicos del paciente.
    *   `PATCH /profile/weight` para actualizar de forma independiente el peso.
    *   `GET /predictions` para descargar el historial del usuario con filtrado mediante query.
*   **`repository/MelanomaRepositoryImpl.kt`:** Implementación física de la interfaz del repositorio. Realiza las llamadas de red usando la API remota, gestiona las excepciones de red y realiza el mapeo de los Data Transfer Objects (DTOs) de red a las entidades de negocio de dominio.

### 📁 Capa de Inyección de Dependencias (`com.melanoma.app.di`)
Configura Hilt para proveer dependencias de forma limpia y desacoplada:
*   **`NetworkModule.kt`:** Provee la instancia única de Retrofit, el cliente HTTP OkHttp configurado con el interceptor de autorización, el serializador Gson y el servicio `ApiService`.
*   **`RepositoryModule.kt`:** Enlaza de manera declarativa la interfaz del repositorio con su implementación física.

---

## 📱 4. Funcionalidades Principales Implementadas

La aplicación móvil ofrece un abanico completo de funcionalidades clínicas y de gestión de usuario:

### 🔑 1. Autenticación y Registro de Usuarios
*   **Pantalla de Login:** Interfaz premium con el logotipo institucional adaptativo (claro/oscuro). Incluye campo de correo, contraseña oculta/visible mediante icono interactivo y validaciones de errores de red o credenciales. Muestra además credenciales de prueba preconfiguradas para agilizar el testeo.
*   **Pantalla de Registro:** Formulario limpio para la creación de cuentas de nuevos usuarios (nombre, correo y contraseña).
*   **Seguridad:** Tras el éxito de autenticación, el token JWT devuelto por el servidor se almacena en memoria local y se inyecta en cada petición HTTP posterior a través del interceptor.

### 📄 2. Consentimiento Informado
*   Antes de acceder al Dashboard, se presenta una pantalla legal obligatoria.
*   Informa al usuario sobre:
    1.  La naturaleza complementaria de la aplicación (sistema de apoyo y triaje, no sustituye al dermatólogo).
    2.  Políticas de privacidad y tratamiento seguro de las imágenes médicas subidas.
    3.  Limitaciones matemáticas del algoritmo de IA.
*   El usuario debe aceptar los términos para habilitar el uso del sistema, garantizando cumplimiento normativo médico.

### 📊 3. Panel de Control (Dashboard)
*   Menú de navegación centralizado y minimalista que da acceso directo a los tres servicios principales:
    *   **Diagnóstico del lunar.**
    *   **Historial de diagnósticos.**
    *   **Mis datos y contraseña (Perfil).**
*   Incluye un botón rápido para cerrar sesión de manera segura.

### 🔍 4. Diagnóstico por Imagen y Subida Multipart
*   **Selector de Imágenes:** Permite interactuar con la galería nativa de Android de forma limpia mediante `rememberLauncherForActivityResult`.
*   **Envío de Datos:** Al pulsar "Predecir", se genera un cuerpo HTTP multipart con la imagen seleccionada y los datos demográficos/clínicos actuales del perfil del usuario (como la edad y los antecedentes familiares de melanoma).
*   **Feedback Visual:** Muestra un indicador de carga circular durante la inferencia en servidor para mantener al usuario informado de la tarea activa.

### 📈 5. Visualización del Reporte Diagnóstico
*   **Tarjetas Dinámicas:** Colores e iconos condicionales basados en el nivel de riesgo:
    *   🔴 **Riesgo Alto (Alerta):** Tarjetas en rojo brillante indicando la necesidad de derivación urgente a un especialista.
    *   🟢 **Riesgo Bajo (Favorable):** Tarjeta en verde suave para lesiones benignas estimadas.
*   **Gráfico de Probabilidades:** Un desglose detallado con barras de progreso horizontales que reflejan la probabilidad estadística estimada por el modelo de IA para cada una de las 8 categorías posibles de lesiones dermatológicas.
*   **Recomendación Médica:** Se muestra el plan de acción determinado por el motor clínico (ej. "Derivación a dermatología para biopsia inmediata").
*   **Exportación a PDF:** Botón directo que invoca al `DownloadManager` de Android para descargar el informe oficial en PDF generado por el backend en la carpeta de descargas del teléfono.

### 📜 6. Historial de Diagnósticos con Buscador
*   Muestra una lista ordenada cronológicamente de todos los diagnósticos previos realizados por el usuario.
*   **Imágenes en Miniatura:** Carga dinámica y eficiente de imágenes a través de Coil, con soporte de caché.
*   **Buscador Integrado:** Caja de búsqueda de texto predictivo que permite buscar por tipo de lesión o resultado en tiempo real sin recargar la pantalla.
*   **Acciones Rápidas:** Descarga directa de PDF de informes antiguos directamente desde la lista de tarjetas y visor de resultados anteriores al hacer clic en un elemento.

### 👤 7. Gestión de Perfil Clínico
*   Permite al usuario visualizar y modificar sus datos médicos históricos personales:
    *   Nombre y apellidos (Lectura).
    *   Edad (Utilizada para ponderar el riesgo clínico).
    *   Antecedentes familiares de melanoma (Selector tipo Checkbox).
    *   Profesión y Código Postal.
    *   Peso (KG) (Actualizado por medio de un endpoint `PATCH` específico).
*   Los cambios se sincronizan directamente con la base de datos del servidor.

---

## 🔌 5. Integración con el Backend
La aplicación móvil se conecta con el backend local a través de la dirección IP adaptada para emuladores de Android:
*   **Dirección Base:** `http://10.0.2.2:8000/`

Cuando la app realiza un diagnóstico, los datos clínicos recopilados en el perfil de usuario se envían junto con la imagen del lunar. El backend ejecuta la inferencia con la red neuronal **ResNet18** y procesa el resultado con el **ClinicalEngine** (motor de reglas médicas heurísticas), devolviendo la clasificación y las recomendaciones que la app móvil renderiza de forma interactiva.

---

*© 2026 Proyecto Melanoma | Documentación técnica del módulo móvil.*
