# Melanoma IA Detection

Aplicación para la detección temprana de melanomas basada en modelos de Deep Learning.
cosas
## ⚠️ Disclaimer Médico

**IMPORTANTE:** Esta aplicación es una herramienta experimental de apoyo y **NO** sustituye el diagnóstico de un profesional médico.
Los resultados proporcionados tienen fines únicamente informativos y educativos.
**Siempre consulte a un especialista dermatólogo** ante cualquier duda, cambio o anomalía en su piel.

## Requisitos

Para ejecutar el proyecto es necesario tener Python 3.x instalado.

Las librerías necesarias son:
- `fastapi`
- `uvicorn`
- `torch`
- `torchvision`
- `pillow` (PIL)

Puedes instalar todas las dependencias ejecutando:

```bash
pip install fastapi uvicorn torch torchvision pillow
```

## Ejecución

Para iniciar la aplicación, sigue estos pasos:

1. **Ejecutar el backend (API):**
   ```bash
   python api.py
   ```
   Esto levantará el servidor en `http://127.0.0.1:8000`.

2. **Ejecutar el frontend:**
   En otra terminal, puedes usar:
   ```bash
   python -m http.server 8080
   ```
   O utilizar el script de utilidad incluido:
   ```bash
   python start_servers.py
   ```

3. **Acceder a la aplicación:**
   Abre tu navegador web en `http://localhost:8080`.

## Estructura del Proyecto

- `api.py`: Backend con FastAPI y lógica de predicción.
- `start_servers.py`: Script para iniciar backend y frontend simultáneamente.
- `bcn20000_model_8classes.pth`: Modelo de PyTorch entrenado.

## Despliegue en Servidor (Acceso Remoto)

Si deseas ejecutar esta aplicación en un servidor (VPS, EC2, etc.) para que sea accesible desde otros dispositivos:

1. **Backend (API):**
   Debes ejecutar uvicorn escuchando en todas las interfaces (`0.0.0.0`):
   ```bash
   uvicorn api:app --host 0.0.0.0 --port 8000
   ```
   *Nota: Asegúrate de que el puerto 8000 esté abierto en el firewall del servidor.*

2. **Frontend:**
   Si usas `python -m http.server`, por defecto escucha en todas las interfaces, pero puedes asegurarlo:
   ```bash
   python -m http.server 8080 --bind 0.0.0.0
   ```
   *Nota: Asegúrate de que el puerto 8080 esté abierto en el firewall del servidor.*

3. **Acceso:**
   Accede desde tu navegador usando la IP pública del servidor: `http://<IP-SERVIDOR>:8080`.

⚠️ **Nota de Seguridad:** Para un entorno de producción real, se recomienda usar **Nginx** o **Apache** como proxy inverso y servir los archivos estáticos del frontend, así como configurar **HTTPS**.

