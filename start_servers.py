import uvicorn
import os
import sys

def get_local_ip():
    import socket
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        # No necesita conexión real, solo fuerza al socket a elegir la interfaz de red correcta
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except Exception:
        return "127.0.0.1"

def main():
    local_ip = get_local_ip()
    print("Iniciando Proyecto Melanoma Unificado...")
    print("Abriendo en:")
    print("  - WEB LOCAL: http://localhost:8000")
    print(f"  - APP MÓVIL: http://{local_ip}:8000")
    
    # Check if we are in the correct directory
    if not os.path.exists("app.py"):
        print("Error: No se encuentra app.py. Asegúrate de ejecutar este script desde la carpeta MergedProject.")
        return

    try:
        # Run uvicorn programmatically
        uvicorn.run(
            "app:app",
            host="0.0.0.0",
            port=8000,
            reload=False,
            workers=1
        )
    except Exception as e:
        print(f"Error al iniciar el servidor: {e}")
        input("Presiona Enter para salir...")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nServidor detenido.")
        sys.exit(0)
