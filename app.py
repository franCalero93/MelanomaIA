from fastapi import FastAPI, File, UploadFile, HTTPException, Request, Form, Depends
from fastapi.responses import JSONResponse, FileResponse, Response
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel
from PIL import Image
import io
import torch
import torch.nn as nn
from torchvision import models as torchvision_models, transforms
import os
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo
import json
from typing import Optional
from sqlalchemy.orm import Session
from sqlalchemy import select, desc, func
from jose import JWTError, jwt
from passlib.context import CryptContext

from generate_report import generate_report
from middleware import AuthMiddleware

# Librería para cifrar contraseñas con bcrypt
from passlib.context import CryptContext



# Import Database & Models
from database import get_db, engine
from models import User, Case, Image as DbImage, InferenceResult, Datos, users_role_enum, Report

import models # Import all models to ensure they are registered

app = FastAPI()

# =========================
# CORS
# =========================
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.add_middleware(AuthMiddleware)

# =========================
# STATIC FILES & TEMPLATES
# =========================
app.mount("/uploads", StaticFiles(directory="uploads"), name="uploads")
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

# =========================
# CONFIGURATION
# =========================
UPLOAD_DIR = "uploads"
if not os.path.exists(UPLOAD_DIR):
    os.makedirs(UPLOAD_DIR)

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
SECRET_KEY = os.getenv("SECRET_KEY")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30
REFRESH_TOKEN_EXPIRE_DAYS = 7

def get_password_hash(password: str) -> str:
    return pwd_context.hash(password)

def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)

def create_access_token(data: dict) -> str:
    to_encode = data.copy()
    expire = datetime.now(ZoneInfo("Europe/Madrid")) + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire, "type": "access"})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)

def create_refresh_token(data: dict) -> str:
    to_encode = data.copy()
    expire = datetime.now(ZoneInfo("Europe/Madrid")) + timedelta(days=REFRESH_TOKEN_EXPIRE_DAYS)
    to_encode.update({"exp": expire, "type": "refresh"})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)

# Mount uploads dir to serve images
app.mount("/uploads", StaticFiles(directory="uploads"), name="uploads")

# =========================
# CONFIGURACIÓN DE SEGURIDAD
# =========================
# Esto crea un "cifrador" de contraseñas usando el algoritmo bcrypt.
# bcrypt convierte "1234" en algo como "$2b$12$LJ3m4ks..." que es imposible de descifrar.
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def get_password_hash(password: str) -> str:
    """
    Recibe una contraseña en texto plano (ej: "1234")
    y devuelve su versión cifrada (ej: "$2b$12$LJ3m4ks...")
    Nunca guardamos la contraseña real en la base de datos.
    """
    return pwd_context.hash(password)

# =========================
# PYDANTIC MODELS (Request Bodies)
# =========================
class UserProfileSchema(BaseModel):
    
    edad: Optional[int] = None
    antecedentes: Optional[str] = None # "si" or "no" in HTML/JS
    profesion: Optional[str] = None
    cp: Optional[str] = None
    name: Optional[str] = None
    first_surname: Optional[str] = None
    second_surname: Optional[str] = None
    birth_date: Optional[str] = None
   
class UpdateWeightSchema(BaseModel):
    weight: float

# =========================
# DATABASE INIT (Ensuring user 1 exists)
# =========================
async def get_current_user_from_token(request: Request, db: Session = Depends(get_db)) -> User:
    auth_header = request.headers.get("Authorization")
    token = None
    
    if auth_header and auth_header.startswith("Bearer "):
        token = auth_header.replace("Bearer ", "")
    else:
        token = request.cookies.get("access_token")
    
    if not token:
        raise HTTPException(status_code=401, detail="No autorizado")
    
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        user_id = int(payload.get("sub"))
        user = db.get(User, user_id)
        
        if not user or not user.is_active:
            raise HTTPException(status_code=401, detail="Usuario invalido")
        
        return user
    except JWTError:
        raise HTTPException(status_code=401, detail="Token invalido")

# =========================
# AUTH ENDPOINTS
# =========================

@app.post("/register")
async def register(
    email: str = Form(...),
    username: str = Form(...),
    password: str = Form(...),
    db: Session = Depends(get_db)
):
    # Verify email is unique
    existing_user = db.query(User).filter(User.email == email).first()
    if existing_user:
        raise HTTPException(status_code=400, detail="El email ya esta registrado")
    
    # Create new user with hashed password
    new_user = User(
        email=email,
        username=username,
        password_hash=get_password_hash(password),
        role="user",
        is_active=True,
            created_at=datetime.now(ZoneInfo("Europe/Madrid"))
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    
    return {"message": "Usuario creado exitosamente", "user_id": new_user.id}

class LoginRequest(BaseModel):
    email: str
    password: str

@app.post("/login")
async def login(request: LoginRequest, response: Response, db: Session = Depends(get_db)):
    user = db.query(User).filter(
        (User.email == request.email) | (func.lower(User.username) == request.email.lower())
    ).first()
    
    if not user or not verify_password(request.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Email o nombre de usuario incorrectos")
    
    # Update last login
    user.last_login = datetime.now(ZoneInfo("Europe/Madrid"))
    db.commit()
    
    # Generate JWT tokens
    access_token = create_access_token(data={"sub": str(user.id), "email": user.email})
    refresh_token = create_refresh_token(data={"sub": str(user.id), "email": user.email})
    
    # Set refresh token in httpOnly cookie
    response.set_cookie(
        key="refresh_token",
        value=refresh_token,
        httponly=True,
        secure=False,
        samesite="lax",
        max_age=60 * 60 * 24 * REFRESH_TOKEN_EXPIRE_DAYS
    )
    
    # Set access token in httpOnly cookie for middleware auth
    response.set_cookie(
        key="access_token",
        value=access_token,
        httponly=True,
        secure=False,
        samesite="lax",
        max_age=60 * ACCESS_TOKEN_EXPIRE_MINUTES
    )
    
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "user_id": user.id,
        "email": user.email,
        "consent_accepted": user.consent_accepted
    }

@app.post("/consent")
async def accept_consent(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user_from_token)
):
    current_user.consent_accepted = True
    db.commit()
    return {"message": "Consentimiento aceptado"}

@app.post("/logout")
async def logout(
    cleanup: bool = True,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user_from_token),
    response: Response = None
):
    current_user.last_logout = datetime.now(ZoneInfo("Europe/Madrid"))
    db.commit()
    
    # Clear cookies
    response.set_cookie(
        key="access_token",
        value="",
        httponly=True,
        max_age=0,
        path="/"
    )
    response.set_cookie(
        key="refresh_token",
        value="",
        httponly=True,
        max_age=0,
        path="/"
    )
    
    if cleanup:
        # Get all image URLs from database
        images = db.query(DbImage).all()
        valid_urls = {img.url for img in images}
        
        # Delete orphaned files
        for filename in os.listdir(UPLOAD_DIR):
            file_path = f"/uploads/{filename}"
            if file_path not in valid_urls:
                try:
                    os.remove(os.path.join(UPLOAD_DIR, filename))
                except Exception as e:
                    print(f"Error deleting {filename}: {e}")
    
    return {"message": "Sesion cerrada exitosamente"}

@app.get("/auth/me")
async def get_me(current_user: User = Depends(get_current_user_from_token)):
    return {
        "id": current_user.id,
        "email": current_user.email,
        "username": current_user.username,
        "role": current_user.role,
        "consent_accepted": current_user.consent_accepted
    }

@app.post("/auth/refresh")
async def refresh_token(request: Request, db: Session = Depends(get_db)):
    # Get refresh token from cookie
    refresh_token = request.cookies.get("refresh_token")
    
    if not refresh_token:
        raise HTTPException(status_code=401, detail="No refresh token")
    
    try:
        # Verify refresh token
        payload = jwt.decode(refresh_token, SECRET_KEY, algorithms=[ALGORITHM])
        
        # Verify it's a refresh token
        if payload.get("type") != "refresh":
            raise HTTPException(status_code=401, detail="Invalid token type")
        
        user_id = int(payload.get("sub"))
        user = db.get(User, user_id)
        
        if not user or not user.is_active:
            raise HTTPException(status_code=401, detail="Usuario invalido")
        
        token_issued_at = datetime.fromtimestamp(payload.get("iat", 0))
        if user.last_logout and token_issued_at < user.last_logout:
            raise HTTPException(status_code=401, detail="Sesión cerrada. Inicia sesión nuevamente.")
        
        # Generate new access token
        new_access_token = create_access_token(data={"sub": str(user.id), "email": user.email})
        
        return {"access_token": new_access_token, "token_type": "bearer"}
        
    except JWTError:
        raise HTTPException(status_code=401, detail="Token invalido o expirado")

# =========================
# CLINICAL ENGINE (FROM web -BACK)
# =========================
label_map = {
    0: {"name": "Nevus", "type": "Benigno"},
    1: {"name": "Melanoma", "type": "Maligno"},
    2: {"name": "Carcinoma basocelular", "type": "Maligno"},
    3: {"name": "Queratosis benigna", "type": "Benigno"},
    4: {"name": "Queratosis actínica", "type": "Maligno"},
    5: {"name": "Carcinoma escamoso", "type": "Maligno"},
    6: {"name": "Dermatofibroma", "type": "Benigno"},
    7: {"name": "Vascular", "type": "Benigno"}
}

class ClinicalEngine:
    def __init__(self):
        self.HIGH_RISK_THRESHOLD = 0.20
        self.MODERATE_RISK_THRESHOLD = 0.10
        self.ASYMMETRY_THRESHOLD = 0.25 

    def calculate_asymmetry(self, image_tensor):
        img = image_tensor.squeeze(0)
        flip_h = torch.flip(img, [2])
        diff_h = torch.mean(torch.abs(img - flip_h)).item()
        flip_v = torch.flip(img, [1])
        diff_v = torch.mean(torch.abs(img - flip_v)).item()
        return max(diff_h, diff_v)

    def evaluate(self, predictions_dict, clinical_data, image_tensor):
        max_malignant_prob = 0.0
        for name, info in label_map.items():
            full_name = info["name"]
            key = f"{full_name} ({info['type']})"
            if info['type'] == 'Maligno' and key in predictions_dict:
                prob = predictions_dict[key]
                if prob > max_malignant_prob:
                    max_malignant_prob = prob

        visual_risk_score = max_malignant_prob / 100.0
        asymmetry_score = self.calculate_asymmetry(image_tensor)
        is_asymmetric = asymmetry_score > self.ASYMMETRY_THRESHOLD

        clinical_boost = 0.0
        age = clinical_data.get('age')
        # Handle 'edad' from form (might be int or str)
        if age:
             try:
                 if int(age) > 50: clinical_boost += 0.10
             except: pass
             
        if clinical_data.get('history_melanoma'): clinical_boost += 0.20
        if clinical_data.get('recent_changes'): clinical_boost += 0.15
        
        final_risk_score = visual_risk_score
        
        result = {
            "score": final_risk_score,
            "classification": "Benigno (Bajo Riesgo)",
            "type": "Benigno", 
            "flags": [],
            "action": "Seguimiento rutinario.",
            "risk_level": "low",
            "details": {
                "visual_score": float(visual_risk_score),
                "clinical_boost": float(clinical_boost),
                "asymmetry_score": float(asymmetry_score)
            }
        }

        if visual_risk_score > self.HIGH_RISK_THRESHOLD:
            result["classification"] = "Alto Riesgo"
            result["type"] = "Sospechoso"
            result["action"] = "Derivación a Dermatología"
            result["risk_level"] = "high"
            result["flags"].append("Probabilidad de Malignidad > 20%")
        elif visual_risk_score > self.MODERATE_RISK_THRESHOLD:
            result["classification"] = "Riesgo Moderado"
            result["type"] = "Seguimiento"
            result["action"] = "Consultar especialista"
            result["risk_level"] = "moderate"
            result["flags"].append("Probabilidad de Malignidad > 10%")

        if result["risk_level"] != "low":
            if is_asymmetric: result["flags"].append("Asimetría detectada")
            if clinical_boost > 0: result["flags"].append("Factores clínicos presentes")

        result["is_high_risk"] = (result["risk_level"] == "high")
        return result

clinical_engine = ClinicalEngine()

# =========================
# ML SETUP
# =========================
try:
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    model = torchvision_models.resnet18(weights=None)
    num_ftrs = model.fc.in_features
    model.fc = nn.Linear(num_ftrs, 8)
    # Load model from current directory
    model.load_state_dict(torch.load("model/bcn20000_model_8classes.pth", map_location=device))
    model = model.to(device)
    model.eval()
    print("Modelo PyTorch cargado correctamente.")
except Exception as e:
    print(f"Error al cargar el modelo PyTorch: {str(e)}")
    try:
         # Try loading from root if not in model/
         model.load_state_dict(torch.load("bcn20000_model_8classes.pth", map_location=device))
         model = model.to(device)
         model.eval()
         print("Modelo PyTorch cargado correctamente (desde root).")
    except:
        model = None
        print("Fallo total carga modelo.")

transform = transforms.Compose([
    transforms.Resize((224, 224)),
    transforms.ToTensor(),
    transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225])
])

# =========================
# FILTRO DE VALIDACIÓN DE PIEL
# =========================
# Este modelo comprueba si la imagen es de piel o no
# antes de enviarla al modelo de diagnóstico.
# Si no es piel, se rechaza la imagen.
try:
    filtro_piel = torchvision_models.resnet18(weights=None)
    filtro_piel.fc = nn.Linear(filtro_piel.fc.in_features, 2)  # 2 categorías: piel / no_piel
    filtro_piel.load_state_dict(torch.load("model/filtro_piel_modelo.pth", map_location=device))
    filtro_piel = filtro_piel.to(device)
    filtro_piel.eval()  # Modo evaluación: solo predice, no aprende
    print("Filtro de validación de piel cargado correctamente.")
except Exception as e:
    filtro_piel = None
    print(f"Error al cargar el filtro de piel: {str(e)}")

def verificar_piel(image_tensor):
    """
    Recibe una imagen ya transformada (tensor) y comprueba si es piel.
    Devuelve True si es piel, False si no lo es.
    """
    if filtro_piel is None:
        return True  # Si el filtro no se cargó, dejamos pasar (no bloqueamos)

    with torch.no_grad():  # No calcular gradientes (más rápido)
        outputs = filtro_piel(image_tensor)
        probabilities = torch.softmax(outputs, dim=1)
        # Categoría 0 = no_piel, Categoría 1 = piel
        prob_piel = probabilities[0][1].item()  # Probabilidad de que sea piel
        return prob_piel > 0.95  # Si es mayor del 95%, es piel

# =========================
# REGISTRO DE USUARIOS
# =========================

# Esquema para recibir los datos del registro.
# Un "esquema" es como un formulario: define qué campos se esperan recibir.
class RegisterSchema(BaseModel):
    email: str       # El correo del usuario
    password: str    # La contraseña en texto plano

@app.post("/register")
async def register(
    data: RegisterSchema,              # Los datos que envía el usuario (email y password)
    db: Session = Depends(get_db)      # La conexión a la base de datos
):
    # PASO 1: Comprobar que el email no exista ya en la base de datos
    existing_user = db.query(User).filter(User.email == data.email).first()
    if existing_user:
        # Si ya existe, devolvemos un error 400 (petición incorrecta)
        raise HTTPException(status_code=400, detail="El email ya está registrado")

    # PASO 2: Cifrar la contraseña (nunca guardamos la contraseña real)
    hashed = get_password_hash(data.password)

    # PASO 3: Crear el nuevo usuario en la base de datos
    new_user = User(
        email=data.email,
        password_hash=hashed,
        role="user",              # Por defecto todos son "user", no "admin"
        is_active=True,           # La cuenta se crea activa
        created_at=datetime.utcnow()  # Fecha y hora actual
    )

    # PASO 4: Guardar en la base de datos
    db.add(new_user)       # Añadimos el usuario a la sesión
    db.commit()            # Confirmamos los cambios (se guarda de verdad)
    db.refresh(new_user)   # Actualizamos el objeto para obtener el id que le asignó la BBDD

    # PASO 5: Devolver la respuesta con el id y email del nuevo usuario
    return {"id": new_user.id, "email": new_user.email}
# =========================
# ROUTES
# =========================
@app.get("/")
async def root(request: Request):
    return templates.TemplateResponse(request=request, name="index.html")

@app.get("/{page}.html")
async def serve_html(request: Request, page: str):
    return templates.TemplateResponse(request=request, name=f"{page}.html")

@app.post("/predict")
async def predict(
    file: UploadFile = File(...),
    age: Optional[int] = Form(None),
    history_melanoma: bool = Form(False),
    recent_changes: bool = Form(False),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user_from_token)
):
    if model is None:
        raise HTTPException(status_code=503, detail="Modelo de machine learning no disponible")

    try:
        contents = await file.read()
        
        # Save image to file system
        timestamp = datetime.now(ZoneInfo("Europe/Madrid")).strftime("%Y%m%d_%H%M%S")
        safe_name = (file.filename or "image").replace("/", "_").replace("\\", "_")
        image_filename = f"{current_user.id}_{timestamp}_{safe_name}"
        image_path = os.path.join(UPLOAD_DIR, image_filename)
        
        with open(image_path, "wb") as f:
            f.write(contents)

        # Preprocess
        image = Image.open(io.BytesIO(contents)).convert("RGB")
        image_tensor = transform(image).unsqueeze(0).to(device)

        # Verificar si la imagen es de piel antes de hacer el diagnóstico
        if not verificar_piel(image_tensor):
            # Si no es piel, borramos la imagen guardada y devolvemos error
            os.remove(image_path)
            raise HTTPException(
                status_code=400,
                detail="La imagen no parece corresponder a una lesión de piel. Por favor, suba una imagen dermatoscópica válida."
            )

        # Inference
        with torch.no_grad():
            outputs = model(image_tensor)
            probabilities = torch.softmax(outputs, dim=1)
            probs_np = probabilities[0].cpu().numpy() * 100

        base_probs = {
            f"{label_map[i]['name']} ({label_map[i]['type']})": float(probs_np[i]) 
            for i in range(len(label_map))
        }

        # Clinical Analysis
        clinical_data = {
            "age": age,
            "history_melanoma": history_melanoma,
            "recent_changes": recent_changes
        }
        
        screening_result = clinical_engine.evaluate(base_probs, clinical_data, image_tensor)

        response = {
            "prediction": screening_result["classification"],
            "type": screening_result["type"],
            "probabilities": base_probs,
            "screening": {
                "score": screening_result["score"],
                "flags": screening_result["flags"],
                "action": screening_result["action"],
                "is_high_risk": screening_result["is_high_risk"]
            }
        }

        # Save to DB (Case, Image, InferenceResult)
        new_case = Case(
            user_id=current_user.id,
            status="DONE",
            created_at=datetime.now(ZoneInfo("Europe/Madrid"))
        )
        db.add(new_case)
        db.flush() # Get ID

        new_image = DbImage(
            case_id=new_case.id,
            url=f"/uploads/{image_filename}", # DB stores relative URL
            provider="local"
        )
        db.add(new_image)
        
        new_inference = InferenceResult(
            case_id=new_case.id,
            model_version="resnet18_v1",
            result_json=response
        )
        db.add(new_inference)
        
        db.commit()
        
        response["case_id"] = new_case.id

        return JSONResponse(content=response, status_code=200)
    except HTTPException:
        raise  # Relanza HTTP exceptions para que FastAPI las maneje correctamente
    except Exception as e:
        print(f"Error en /predict: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error al procesar la imagen: {str(e)}")


@app.get("/predictions")
async def get_predictions(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user_from_token)
):
    # Retrieve cases with their images and inference results
    stmt = (
        select(Case)
        .where(Case.user_id == current_user.id)
        .order_by(desc(Case.created_at))
    )
    result = db.execute(stmt)
    cases = result.scalars().all()
    
    output = []
    for case in cases:
        # Assuming one image and one result per case for now
        image = case.images[0] if case.images else None
        inf = case.inference_results[0] if case.inference_results else None
        report = db.scalar(select(Report).where(Report.case_id == case.id))
        
        if image and inf:
            res_json = inf.result_json
            output.append({
                "case_id": case.id,
                "image_path": image.url,
                "prediction": res_json.get("prediction", "Unknown"),
                "type": res_json.get("type", "Unknown"),
                "probabilities": res_json.get("probabilities", {}),
                "created_at": case.created_at.isoformat(),
                "user_name": str(current_user.email),
                "screening": res_json.get("screening", {}),
                "has_report": report is not None,
                "report_created_at": report.created_at.isoformat() if report else None
            })
            
    return output


@app.get("/reports/{case_id}/pdf")
async def download_report(
    case_id: int,
    regenerate: bool = False,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user_from_token)
):
    stmt = select(Case).where(Case.id == case_id, Case.user_id == current_user.id)
    case = db.scalar(stmt)
    
    if not case:
        raise HTTPException(status_code=404, detail="Caso no encontrado")
    
    existing_report = db.scalar(select(Report).where(Report.case_id == case_id))
    
    if existing_report and os.path.exists(existing_report.url_pdf) and not regenerate:
        return FileResponse(
            path=existing_report.url_pdf,
            media_type="application/pdf",
            headers={"Content-Disposition": f"attachment; filename=Informe_Melanoma_{case_id}.pdf"}
        )
    
    image = case.images[0] if case.images else None
    inference = case.inference_results[0] if case.inference_results else None
    
    if not image or not inference:
        raise HTTPException(status_code=404, detail="Datos del caso no disponibles")
    
    datos = db.scalar(select(Datos).where(Datos.user_id == current_user.id))
    
    res_json = inference.result_json
    screening = res_json.get("screening", {})
    
    clinical_factors = {
        "age_over_50": datos.edad > 50 if datos and datos.edad else False,
        "family_history": datos.antecedentes if datos and datos.antecedentes is not None else False,
        "recent_changes": False,
        "clinical_boost": screening.get("score", 0) - max(
            [p / 100 for p in res_json.get("probabilities", {}).values() if isinstance(p, (int, float))] or [0]
        )
    }
    
    details = screening.get("details", {}) if isinstance(screening.get("details"), dict) else {}
    
    report_data = {
        "case_id": case.id,
        "technician_email": current_user.email,
        "edad": datos.edad if datos else None,
        "profesion": datos.profesion if datos else None,
        "codigo_postal": datos.codigo_postal if datos else None,
        "peso": datos.peso if datos else None,
        "altura": datos.altura if datos else None,
        "antecedentes": datos.antecedentes if datos else None,
        "analysis_date": case.created_at.astimezone(ZoneInfo("Europe/Madrid")).strftime("%d/%m/%Y %H:%M"),
        "clinical_factors": clinical_factors,
        "prediction": res_json.get("prediction", "Unknown"),
        "lesion_type": res_json.get("type", "Unknown"),
        "risk_score": screening.get("score", 0),
        "asymmetry_score": details.get("asymmetry_score", 0),
        "recommended_action": screening.get("action", "N/A"),
        "flags": screening.get("flags", []),
        "probabilities": res_json.get("probabilities", {}),
        "image_path": image.url
    }
    
    pdf_bytes = generate_report(report_data)
    
    reports_dir = "reports"
    if not os.path.exists(reports_dir):
        os.makedirs(reports_dir)
    
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    pdf_filename = f"report_{case_id}_{timestamp}.pdf"
    pdf_path = os.path.join("reports", pdf_filename)
    
    with open(pdf_path, 'wb') as f:
        f.write(pdf_bytes)
    
    new_report = Report(
        case_id=case_id,
        url_pdf=pdf_path
    )
    db.add(new_report)
    db.commit()

    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": f"attachment; filename=Informe_Melanoma_{case_id}.pdf"}
    )


@app.get("/reports/{case_id}/pdf/view")
async def view_report(
    case_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user_from_token)
):
    stmt = select(Case).where(Case.id == case_id, Case.user_id == current_user.id)
    case = db.scalar(stmt)
    
    if not case:
        raise HTTPException(status_code=404, detail="Caso no encontrado")
    
    existing_report = db.scalar(select(Report).where(Report.case_id == case_id))
    
    if not existing_report:
        raise HTTPException(status_code=404, detail="El informe aún no ha sido generado. Use el botón 'Descargar Informe PDF' para generarlo.")
    
    if not os.path.exists(existing_report.url_pdf):
        raise HTTPException(status_code=404, detail="El archivo del informe no se encuentra en el servidor.")
    
    return FileResponse(
        path=existing_report.url_pdf,
        media_type="application/pdf",
        headers={"Content-Disposition": f"attachment; filename=Informe_Melanoma_{case_id}.pdf"}
    )


@app.get("/profile")
async def get_profile(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user_from_token)
):
    # Check for existing profile (Datos)
    datos = db.scalar(select(Datos).where(Datos.user_id == current_user.id))
    
    if not datos:
        return {}
    
    return {
        "edad": datos.edad,
        "antecedentes": "si" if datos.antecedentes else "no",
        "profesion": datos.profesion,
        "cp": datos.codigo_postal,
        "weight": datos.peso, # Added support
        "name": "" # Not in Datos
    }

@app.post("/profile")
async def update_profile(
    profile: UserProfileSchema,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user_from_token)
):
    datos = db.scalar(select(Datos).where(Datos.user_id == current_user.id))
    
    is_antecedentes = True if profile.antecedentes and profile.antecedentes.lower() == "si" else False

    if not datos:
        datos = Datos(
            user_id=current_user.id,
            edad=profile.edad,
            antecedentes=is_antecedentes,
            profesion=profile.profesion,
            codigo_postal=profile.cp
        )
        db.add(datos)
    else:
        datos.edad = profile.edad
        datos.antecedentes = is_antecedentes
        datos.profesion = profile.profesion
        datos.codigo_postal = profile.cp
    
    db.commit()
    return {"message": "Perfil actualizado con éxito"}

@app.patch("/profile/weight")
async def update_weight(
    weight_data: UpdateWeightSchema,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user_from_token)
):
    datos = db.scalar(select(Datos).where(Datos.user_id == current_user.id))
    
    if not datos:
        # Create profile if not exists
        datos = Datos(user_id=current_user.id, peso=weight_data.weight)
        db.add(datos)
    else:
        datos.peso = weight_data.weight
        
    db.commit()
    return {"message": "Peso actualizado con éxito"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)
