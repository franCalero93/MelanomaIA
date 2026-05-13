from fastapi import FastAPI, File, UploadFile, HTTPException, Request, Form, Depends, Response
from fastapi.responses import JSONResponse, FileResponse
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
from typing import Optional, List
from sqlalchemy.orm import Session
from sqlalchemy import select, desc, func
from jose import JWTError, jwt
import bcrypt

# Custom modules from Diego's branch
from generate_report import generate_report
from middleware import AuthMiddleware

# Import Database & Models
from database import get_db, engine, Base
from models import User, Case, Image as DbImage, InferenceResult, Datos, users_role_enum, Report

# Ensure tables are created
Base.metadata.create_all(bind=engine)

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

# Authentication Middleware from Diego
app.add_middleware(AuthMiddleware)

# =========================
# STATIC FILES & TEMPLATES
# =========================
app.mount("/static", StaticFiles(directory="static"), name="static")
app.mount("/uploads", StaticFiles(directory="uploads"), name="uploads")
templates = Jinja2Templates(directory="templates")

# =========================
# CONFIGURATION
# =========================
UPLOAD_DIR = "uploads"
if not os.path.exists(UPLOAD_DIR):
    os.makedirs(UPLOAD_DIR)

SECRET_KEY = os.getenv("SECRET_KEY", "SUPER_SECRET_KEY_FOR_MELANOMA_IA")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60 * 24 * 7 # 1 week
REFRESH_TOKEN_EXPIRE_DAYS = 7

def get_password_hash(password: str) -> str:
    return bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')

def verify_password(plain_password: str, hashed_password: str) -> bool:
    try:
        return bcrypt.checkpw(plain_password.encode('utf-8'), hashed_password.encode('utf-8'))
    except Exception:
        return False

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

# =========================
# AUTH DEPENDENCY
# =========================
async def get_current_user_from_token(request: Request, db: Session = Depends(get_db)) -> User:
    auth_header = request.headers.get("Authorization")
    token = None
    
    if auth_header and auth_header.startswith("Bearer "):
        token = auth_header.replace("Bearer ", "")
    else:
        token = request.cookies.get("access_token")
    
    if not token:
        # Fallback for development if no user exists and no token
        user = db.query(User).filter(User.id == 1).first()
        if user: return user
        raise HTTPException(status_code=401, detail="No autorizado")
    
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        user_id_str = payload.get("sub")
        if not user_id_str:
            raise HTTPException(status_code=401, detail="Token invalido")
        
        user_id = int(user_id_str)
        user = db.get(User, user_id)
        
        if not user or not user.is_active:
            raise HTTPException(status_code=401, detail="Usuario invalido")
        
        return user
    except JWTError:
        raise HTTPException(status_code=401, detail="Token invalido")

# =========================
# PYDANTIC MODELS
# =========================
class UserProfileSchema(BaseModel):
    edad: Optional[int] = None
    antecedentes: Optional[str] = None
    profesion: Optional[str] = None
    cp: Optional[str] = None
    name: Optional[str] = None
    first_surname: Optional[str] = None
    second_surname: Optional[str] = None
    birth_date: Optional[str] = None
   
class UpdateWeightSchema(BaseModel):
    weight: float

class LoginRequest(BaseModel):
    email: str
    password: str

class RegisterRequest(BaseModel):
    email: str
    username: str
    password: str

# =========================
# CLINICAL ENGINE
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

        visual_risk_score = max_malignant_prob
        asymmetry_score = self.calculate_asymmetry(image_tensor)
        is_asymmetric = asymmetry_score > self.ASYMMETRY_THRESHOLD

        clinical_boost = 0.0
        age = clinical_data.get('age')
        if age:
             try:
                 if int(age) > 50: clinical_boost += 0.10
             except: pass
             
        if clinical_data.get('history_melanoma'): clinical_boost += 0.20
        if clinical_data.get('recent_changes'): clinical_boost += 0.15
        
        final_risk_score = min(1.0, visual_risk_score + clinical_boost)
        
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
    model_path = "model/bcn20000_model_8classes.pth"
    if not os.path.exists(model_path): model_path = "bcn20000_model_8classes.pth"
    model.load_state_dict(torch.load(model_path, map_location=device))
    model = model.to(device)
    model.eval()
    print("Modelo PyTorch cargado correctamente.")
except Exception as e:
    model = None
    print(f"Error al cargar el modelo PyTorch: {str(e)}")

transform = transforms.Compose([
    transforms.Resize((224, 224)),
    transforms.ToTensor(),
    transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225])
])

# Skin Filter from Diego
try:
    filtro_piel = torchvision_models.resnet18(weights=None)
    filtro_piel.fc = nn.Linear(filtro_piel.fc.in_features, 2)
    filtro_piel_path = "model/filtro_piel_modelo.pth"
    if not os.path.exists(filtro_piel_path): filtro_piel_path = "filtro_piel_modelo.pth"
    filtro_piel.load_state_dict(torch.load(filtro_piel_path, map_location=device))
    filtro_piel = filtro_piel.to(device)
    filtro_piel.eval()
    print("Filtro de validación de piel cargado correctamente.")
except Exception as e:
    filtro_piel = None
    print(f"Error al cargar el filtro de piel: {str(e)}")

def verificar_piel(image_tensor):
    if filtro_piel is None: return True
    with torch.no_grad():
        outputs = filtro_piel(image_tensor)
        probabilities = torch.softmax(outputs, dim=1)
        prob_piel = probabilities[0][1].item()
        return prob_piel > 0.95

# =========================
# ROUTES
# =========================
@app.get("/")
async def root(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})

@app.get("/{page}.html")
async def serve_html(request: Request, page: str):
    try:
        return templates.TemplateResponse(f"{page}.html", {"request": request})
    except:
        raise HTTPException(status_code=404, detail="Página no encontrada")

# =========================
# AUTH ENDPOINTS
# =========================
@app.post("/register")
async def register(
    request: Request,
    email: Optional[str] = Form(None),
    username: Optional[str] = Form(None),
    password: Optional[str] = Form(None),
    db: Session = Depends(get_db)
):
    # Try to get data from JSON if Form is empty
    if email is None:
        try:
            data = await request.json()
            email = data.get("email")
            username = data.get("username") or email.split("@")[0]
            password = data.get("password")
        except:
            raise HTTPException(status_code=400, detail="Datos de registro no encontrados")

    if not email or not password:
        raise HTTPException(status_code=400, detail="Email y contraseña son obligatorios")
        
    existing_user = db.query(User).filter((User.email == email) | (User.username == username)).first()
    if existing_user:
        raise HTTPException(status_code=400, detail="El email o nombre de usuario ya está registrado")
    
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
    
    # Generate token for mobile app compatibility (it expects AuthResponse)
    access_token = create_access_token(data={"sub": str(new_user.id), "email": new_user.email})
    
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "user": {
            "id": str(new_user.id),
            "email": new_user.email,
            "full_name": username
        },
        "message": "Usuario creado exitosamente"
    }

@app.post("/login")
async def login(request: LoginRequest, response: Response, db: Session = Depends(get_db)):
    user = db.query(User).filter(
        (User.email == request.email) | (func.lower(User.username) == request.email.lower())
    ).first()
    
    if not user or not verify_password(request.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Credenciales incorrectas")
    
    user.last_login = datetime.now(ZoneInfo("Europe/Madrid"))
    db.commit()
    
    access_token = create_access_token(data={"sub": str(user.id), "email": user.email})
    refresh_token = create_refresh_token(data={"sub": str(user.id), "email": user.email})
    
    response.set_cookie(key="refresh_token", value=refresh_token, httponly=True, max_age=60*60*24*7)
    response.set_cookie(key="access_token", value=access_token, httponly=True, max_age=60*60*24)
    
    # Unified response for both Web and Mobile
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "user_id": user.id,
        "email": user.email,
        "consent_accepted": user.consent_accepted,
        "user": {
            "id": str(user.id),
            "email": user.email,
            "full_name": user.username or user.email.split("@")[0]
        }
    }

@app.post("/logout")
async def logout(
    cleanup: bool = True,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user_from_token),
    response: Response = None
):
    current_user.last_logout = datetime.now(ZoneInfo("Europe/Madrid"))
    db.commit()
    
    if response:
        response.set_cookie(key="access_token", value="", max_age=0)
        response.set_cookie(key="refresh_token", value="", max_age=0)
    
    if cleanup:
        images = db.query(DbImage).all()
        valid_urls = {img.url for img in images}
        for filename in os.listdir(UPLOAD_DIR):
            if f"/uploads/{filename}" not in valid_urls:
                try: os.remove(os.path.join(UPLOAD_DIR, filename))
                except: pass
    
    return {"message": "Sesion cerrada exitosamente"}

@app.post("/predict")
async def predict(
    file: UploadFile = File(...),
    age: Optional[str] = Form(None),
    history_melanoma: Optional[str] = Form("false"),
    recent_changes: Optional[str] = Form("false"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user_from_token)
):
    if model is None: raise HTTPException(status_code=503, detail="Modelo no disponible")

    try:
        contents = await file.read()
        timestamp = datetime.now(ZoneInfo("Europe/Madrid")).strftime("%Y%m%d_%H%M%S")
        image_filename = f"{current_user.id}_{timestamp}_{file.filename}"
        image_path = os.path.join(UPLOAD_DIR, image_filename)
        
        with open(image_path, "wb") as f: f.write(contents)

        image = Image.open(io.BytesIO(contents)).convert("RGB")
        image_tensor = transform(image).unsqueeze(0).to(device)

        if not verificar_piel(image_tensor):
            os.remove(image_path)
            raise HTTPException(status_code=400, detail="La imagen no parece ser de piel.")

        with torch.no_grad():
            outputs = model(image_tensor)
            probs = torch.softmax(outputs, dim=1)[0].cpu().numpy()

        base_probs = {f"{label_map[i]['name']} ({label_map[i]['type']})": float(probs[i]) for i in range(8)}
        
        final_age = int(age) if age and age.isdigit() else None
        final_history = str(history_melanoma).lower() in ["true", "1", "si"]
        final_recent = str(recent_changes).lower() in ["true", "1", "si"]

        screening = clinical_engine.evaluate(base_probs, {"age": final_age, "history_melanoma": final_history, "recent_changes": final_recent}, image_tensor)

        new_case = Case(user_id=current_user.id, status="DONE", created_at=datetime.now(ZoneInfo("Europe/Madrid")))
        db.add(new_case)
        db.flush()

        response_data = {
            "case_id": new_case.id,
            "prediction": screening["classification"],
            "type": screening["type"],
            "probabilities": base_probs,
            "screening": screening
        }

        db.add(DbImage(case_id=new_case.id, url=f"/uploads/{image_filename}", provider="local"))
        db.add(InferenceResult(case_id=new_case.id, model_version="resnet18_v1", result_json=response_data))
        db.commit()

        return response_data
    except HTTPException: raise
    except Exception as e: raise HTTPException(status_code=500, detail=str(e))

@app.get("/predictions")
async def get_predictions(db: Session = Depends(get_db), current_user: User = Depends(get_current_user_from_token)):
    cases = db.query(Case).filter(Case.user_id == current_user.id).order_by(desc(Case.created_at)).all()
    output = []
    for case in cases:
        img = case.images[0] if case.images else None
        inf = case.inference_results[0] if case.inference_results else None
        report = db.scalar(select(Report).where(Report.case_id == case.id))
        if img and inf:
            res = inf.result_json
            output.append({
                "case_id": case.id,
                "image_path": img.url,
                "prediction": res.get("prediction"),
                "type": res.get("type"),
                "probabilities": res.get("probabilities"),
                "screening": res.get("screening"),
                "created_at": case.created_at.isoformat(),
                "user_name": current_user.email,
                "has_report": report is not None,
                "report_created_at": report.created_at.isoformat() if report else None
            })
    return output

@app.get("/reports/{case_id}/pdf")
@app.get("/reporte/{case_id}/pdf") # Alias for mobile app compatibility
async def download_report(case_id: int, regenerate: bool = False, db: Session = Depends(get_db), current_user: User = Depends(get_current_user_from_token)):
    case = db.scalar(select(Case).where(Case.id == case_id, Case.user_id == current_user.id))
    if not case: raise HTTPException(status_code=404, detail="Caso no encontrado")
    
    existing = db.scalar(select(Report).where(Report.case_id == case_id))
    if existing and os.path.exists(existing.url_pdf) and not regenerate:
        return FileResponse(existing.url_pdf, media_type="application/pdf", filename=f"Informe_{case_id}.pdf")
    
    img = case.images[0] if case.images else None
    inf = case.inference_results[0] if case.inference_results else None
    datos = db.scalar(select(Datos).where(Datos.user_id == current_user.id))
    
    report_data = {
        "case_id": case.id,
        "technician_email": current_user.email,
        "edad": datos.edad if datos else None,
        "profesion": datos.profesion if datos else None,
        "codigo_postal": datos.codigo_postal if datos else None,
        "analysis_date": case.created_at.strftime("%d/%m/%Y %H:%M"),
        "prediction": inf.result_json.get("prediction"),
        "lesion_type": inf.result_json.get("type"),
        "risk_score": inf.result_json.get("screening", {}).get("score", 0),
        "recommended_action": inf.result_json.get("screening", {}).get("action"),
        "flags": inf.result_json.get("screening", {}).get("flags", []),
        "probabilities": inf.result_json.get("probabilities"),
        "image_path": img.url if img else None
    }
    
    pdf_bytes = generate_report(report_data)
    pdf_path = f"reports/report_{case_id}.pdf"
    os.makedirs("reports", exist_ok=True)
    with open(pdf_path, "wb") as f: f.write(pdf_bytes)
    
    if not existing: db.add(Report(case_id=case_id, url_pdf=pdf_path))
    else: existing.url_pdf = pdf_path
    db.commit()
    
    return Response(content=pdf_bytes, media_type="application/pdf")

@app.get("/reports/{case_id}/pdf/view")
async def view_report(case_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user_from_token)):
    report = db.scalar(select(Report).where(Report.case_id == case_id))
    if not report or not os.path.exists(report.url_pdf): raise HTTPException(status_code=404)
    return FileResponse(report.url_pdf, media_type="application/pdf")

@app.get("/profile")
async def get_profile(db: Session = Depends(get_db), current_user: User = Depends(get_current_user_from_token)):
    d = db.scalar(select(Datos).where(Datos.user_id == current_user.id))
    return {"edad": d.edad, "antecedentes": "si" if d.antecedentes else "no", "profesion": d.profesion, "cp": d.codigo_postal, "weight": d.peso} if d else {}

@app.post("/profile")
async def update_profile(profile: UserProfileSchema, db: Session = Depends(get_db), current_user: User = Depends(get_current_user_from_token)):
    d = db.scalar(select(Datos).where(Datos.user_id == current_user.id))
    if not d:
        d = Datos(user_id=current_user.id, edad=profile.edad, antecedentes=profile.antecedentes=="si", profesion=profile.profesion, codigo_postal=profile.cp)
        db.add(d)
    else:
        d.edad, d.antecedentes, d.profesion, d.codigo_postal = profile.edad, profile.antecedentes=="si", profile.profesion, profile.cp
    db.commit()
    return {"message": "Perfil actualizado"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
