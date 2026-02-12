import uvicorn
import os
import sys

def main():
    print("Iniciando Proyecto Melanoma Unificado...")
    print("Abriendo en http://127.0.0.1:8000")
    
    # Check if we are in the correct directory
    if not os.path.exists("app.py"):
        print("Error: No se encuentra app.py. Asegúrate de ejecutar este script desde la carpeta MergedProject.")
        return

    try:
        # Run uvicorn programmatically
        uvicorn.run("app:app", host="127.0.0.1", port=8000, reload=True)
    except Exception as e:
        print(f"Error al iniciar el servidor: {e}")
        input("Presiona Enter para salir...")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nServidor detenido.")
        sys.exit(0)
