"""
Seeds de prueba para el proyecto Melanoma IA.
Ejecutar con: python seeds.py
"""

from sqlalchemy import text
from database import engine, SessionLocal
from models import Base, User, Case, Datos, InferenceResult
from datetime import datetime, timezone
import hashlib


def hash_password(password: str) -> str:
    """Hash simple para contraseñas de prueba."""
    return hashlib.sha256(password.encode()).hexdigest()


def run_seeds():
    # Creación de todas las tablas para probar el proyecto
    Base.metadata.create_all(bind=engine)

    db = SessionLocal()

    try:
        # -------------------------
        # USUARIOS DE PRUEBA. Se introducen todos los compañeros del proyecto.
        # Todas las contraseñas son "1234" excepto el admin que es "admin123".
        # -------------------------
        miembros = [
            "fcr0025@alu.medac.es",
            "pnn0001@alu.medac.es",
            "cfb0011@alu.medac.es",
            "acv0054@alu.medac.es",
            "dsm0033@alu.medac.es",
            "alg0098@alu.medac.es",
            "jop0014@alu.medac.es",
            "jaime.moya@davante.es",
        ]

        usuarios = [
            User(
                id=1,
                email="admin@melanoma.com",
                password_hash=hash_password("admin123"),
                role="admin",
                is_active=True,
                created_at=datetime.now(timezone.utc)
            ),
        ]

        for i, email in enumerate(miembros, start=2):
            usuarios.append(User(
                id=i,
                email=email,
                password_hash=hash_password("1234"),
                role="user",
                is_active=True,
                created_at=datetime.now(timezone.utc)
            ))

        for usuario in usuarios:
            existe = db.get(User, usuario.id)
            if not existe:
                db.add(usuario)
                print(f"  Usuario creado: {usuario.email}")
            else:
                print(f"  Usuario ya existe: {usuario.email}")

        db.commit()

        # -------------------------
        # DATOS DE PERFIL
        # -------------------------
        # Perfil básico para cada usuario (se puede editar luego desde la app)
        num_usuarios = 1 + len(miembros)  # admin + miembros
        perfiles = [
            Datos(
                user_id=uid,
                edad=None,
                antecedentes=None,
                profesion=None,
                codigo_postal=None,
                peso=None,
                altura=None,
                created_at=datetime.now(timezone.utc)
            )
            for uid in range(1, num_usuarios + 1)
        ]

        for perfil in perfiles:
            existe = db.query(Datos).filter(Datos.user_id == perfil.user_id).first()
            if not existe:
                db.add(perfil)
                print(f"  Perfil creado para usuario ID: {perfil.user_id}")
            else:
                print(f"  Perfil ya existe para usuario ID: {perfil.user_id}")

        db.commit()

        # -------------------------
        # CASOS Y RESULTADOS. Cada usuario tiene su caso
        # -------------------------
        # Alternamos diagnósticos para que haya variedad
        diagnosticos = [
            {"label": "Nevus",               "type": "Benigno",  "confidence": 0.92},
            {"label": "Melanoma",            "type": "Maligno",  "confidence": 0.87},
            {"label": "Carcinoma Basocelular","type": "Maligno",  "confidence": 0.81},
            {"label": "Queratosis Seborreica","type": "Benigno",  "confidence": 0.78},
            {"label": "Nevus",               "type": "Benigno",  "confidence": 0.95},
            {"label": "Melanoma",            "type": "Maligno",  "confidence": 0.90},
            {"label": "Dermatofibroma",      "type": "Benigno",  "confidence": 0.84},
            {"label": "Nevus",               "type": "Benigno",  "confidence": 0.88},
            {"label": "Queratosis Actínica", "type": "Maligno",  "confidence": 0.76},
        ]

        for uid in range(1, num_usuarios + 1):
            case_id = uid
            diag = diagnosticos[uid - 1]

            existe_caso = db.get(Case, case_id)
            if not existe_caso:
                caso = Case(id=case_id, user_id=uid, status="DONE", created_at=datetime.now(timezone.utc))
                db.add(caso)
                print(f"  Caso creado ID: {case_id} para usuario ID: {uid}")
            else:
                print(f"  Caso ya existe ID: {case_id}")

        db.commit()

        for uid in range(1, num_usuarios + 1):
            case_id = uid
            diag = diagnosticos[uid - 1]

            existe_resultado = db.get(InferenceResult, case_id)
            if not existe_resultado:
                resultado = InferenceResult(
                    id=case_id,
                    case_id=case_id,
                    model_version="bcn20000_v1",
                    result_json={
                        "label": diag["label"],
                        "type": diag["type"],
                        "confidence": diag["confidence"],
                    },
                    created_at=datetime.now(timezone.utc)
                )
                db.add(resultado)
                print(f"  Resultado creado para caso ID: {case_id} — {diag['label']} ({diag['type']})")
            else:
                print(f"  Resultado ya existe para caso ID: {case_id}")

        db.commit()

        # -------------------------
        # RESETEAR CONTADORES DE IDs
        # -------------------------
        # Necesario para que la app pueda crear nuevos registros sin conflictos
        with engine.connect() as conn:
            conn.execute(text("SELECT setval('users_id_seq', (SELECT MAX(id) FROM users))"))
            conn.execute(text("SELECT setval('cases_id_seq', (SELECT MAX(id) FROM cases))"))
            conn.execute(text("SELECT setval('inference_results_id_seq', (SELECT MAX(id) FROM inference_results))"))
            conn.commit()
        print("  Contadores de IDs actualizados.")

        print("\nSeeds completados con exito.")
        print("\nUsuarios disponibles:")
        print("  admin@melanoma.com  / admin123  (rol: admin)")
        for email in miembros:
            print(f"  {email}  / 1234  (rol: user)")

    except Exception as e:
        db.rollback()
        print(f"\nError al ejecutar seeds: {e}")
        raise
    finally:
        db.close()


if __name__ == "__main__":
    print("Ejecutando seeds de prueba...\n")
    run_seeds()
