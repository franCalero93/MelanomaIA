# Proyecto Melanoma IA - Aplicación Móvil (Android)

Esta es la aplicación móvil nativa desarrollada con **Kotlin** y **Jetpack Compose** para el diagnóstico de melanoma mediante Inteligencia Artificial.

## 🚀 Estado Actual (Versión 1.1.0)

La aplicación ha sido estructurada siguiendo los principios de **Clean Architecture** y **MVVM**, facilitando su escalabilidad y mantenimiento.

### Características Principales Implementadas:

1.  **Sistema de Autenticación Real**:
    *   Soporte para múltiples usuarios mediante registro e inicio de sesión.
    *   Integración con el backend para validación de credenciales.
    *   Gestión de sesiones segura mediante tokens JWT.
    *   Inyección automática del token de autorización en todas las peticiones a la API mediante interceptores de OkHttp.

2.  **Pantallas Principales**:
    *   **Login**: Acceso seguro con validación de errores.
    *   **Registro**: Creación de nuevas cuentas de usuario.
    *   **Consentimiento Informado**: Pantalla legal obligatoria antes del uso de la herramienta diagnóstica.
    *   **Dashboard**: Panel principal de navegación por los servicios.
    *   **Diagnóstico del Lunar**: Interfaz para cargar imágenes desde la galería y enviarlas a analizar.
    *   **Historial de Diagnósticos**: Espacio preparado para visualizar los resultados previos del usuario.

3.  **Arquitectura Técnica**:
    *   **UI**: Jetpack Compose con Material Design 3 (Estética Premium).
    *   **Inyección de Dependencias**: Dagger Hilt.
    *   **Networking**: Retrofit 2 + OkHttp 4.
    *   **Gestión de Estado**: ViewModel con Flow y State.
    *   **Navegación**: Sistema de navegación basado en estados dentro de `MainActivity`.

## 🛠️ Estructura del Proyecto

*   `app/src/main/java/com/melanoma/app/core`: Utilidades compartidas, networking y gestión de tokens.
*   `app/src/main/java/com/melanoma/app/data`: Implementación de repositorios y acceso a datos remotos (Retrofit).
*   `app/src/main/java/com/melanoma/app/domain`: Modelos de negocio, interfaces de repositorios y casos de uso.
*   `app/src/main/java/com/melanoma/app/presentation`: Pantallas (Composables), ViewModels y Temas.
*   `app/src/main/java/com/melanoma/app/di`: Módulos de Dagger Hilt para la inyección de dependencias.

## 📖 Documentación Completa

Para una descripción detallada de la arquitectura, componentes, flujos de pantalla e integraciones de la aplicación móvil, consulte la [Documentación Completa (DOCUMENTACION.md)](file:///c:/Users/fcr19/GitHub/GitHub/MelanomaIAMerged/appMovil/DOCUMENTACION.md).

## ⚙️ Configuración del Servidor

La aplicación está configurada para conectarse a un backend local en la dirección:
`http://10.0.2.2:8000/` (Dirección especial de Android para acceder al localhost del PC).

## 👥 Equipo de Desarrollo (Mobile)

*   **Francisco Calero**
*   **Christian Flor**
*   **Paula Navarro Núñez**

---
*© 2026 Proyecto Melanoma | Desarrollado con ❤️ para la salud dermatológica.*
