from fastapi import FastAPI, File, UploadFile, HTTPException, Request, Form, Depends, Response
from fastapi.responses import StreamingResponse
from fpdf import FPDF
import io
from fastapi.responses import JSONResponse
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
from datetime import datetime, timedelta
import json
from typing import Optional, List
from sqlalchemy.orm import Session
from sqlalchemy import select, desc
from jose import JWTError, jwt
from passlib.context import CryptContext
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm

# Import Database & Models
from database import get_db, engine, Base
from models import User, Case, Image as DbImage, InferenceResult, Datos, users_role_enum

# Ensure tables are created
Base.metadata.create_all(bind=engine)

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

# =========================
# STATIC FILES & TEMPLATES
# =========================
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

# =========================
# CONFIGURATION
# =========================
UPLOAD_DIR = "uploads"
if not os.path.exists(UPLOAD_DIR):
    os.makedirs(UPLOAD_DIR)

# Mount uploads dir to serve images
app.mount("/uploads", StaticFiles(directory="uploads"), name="uploads")

# =========================
# PYDANTIC MODELS (Request Bodies)
# =========================
class UserProfileSchema(BaseModel):
    edad: Optional[int] = None
    antecedentes: Optional[str] = None
    profesion: Optional[str] = None
    cp: Optional[str] = None
    name: Optional[str] = None 
   
class UpdateWeightSchema(BaseModel):
    weight: float

class LoginRequest(BaseModel):
    email: str
    password: str

class RegisterRequest(BaseModel):
    email: str
    password: str
    full_name: str

class Token(BaseModel):
    access_token: str
    token_type: str
    user: dict

# =========================
# SECURITY CONFIG
# =========================
SECRET_KEY = "SUPER_SECRET_KEY_FOR_MELANOMA_IA" # In production, use env variable
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60 * 24 * 7 # 1 week

pwd_context = CryptContext(schemes=["pbkdf2_sha256"], deprecated="auto")
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="login", auto_error=False)

def verify_password(plain_password, hashed_password):
    return pwd_context.verify(plain_password, hashed_password)

def get_password_hash(password):
    return pwd_context.hash(password)

def create_access_token(data: dict):
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

# =========================
# DATABASE INIT (Ensuring user 1 exists)
# =========================
def get_current_user(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)) -> User:
    credentials_exception = HTTPException(
        status_code=401,
        detail="No se pudo validar las credenciales",
        headers={"WWW-Authenticate": "Bearer"},
    )
    
    # Fallback for development if no token is provided
    if not token:
        user = db.query(User).filter(User.id == 1).first()
        if not user:
            user = User(
                id=1,
                email="default@user.com",
                password_hash=get_password_hash("default"),
                role="user",
                is_active=True
            )
            db.add(user)
            db.commit()
            db.refresh(user)
        return user

    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        email: str = payload.get("sub")
        if email is None:
            raise credentials_exception
    except JWTError:
        raise credentials_exception
        
    user = db.query(User).filter(User.email == email).first()
    if user is None:
        raise credentials_exception
    return user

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

        visual_risk_score = max_malignant_prob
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
# ROUTES
# =========================
@app.get("/")
async def root(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})

@app.get("/{page}.html")
async def serve_html(request: Request, page: str):
    return templates.TemplateResponse(f"{page}.html", {"request": request})

# =========================
# AUTH ENDPOINTS
# =========================
@app.post("/register")
async def register(request: RegisterRequest, db: Session = Depends(get_db)):
    db_user = db.query(User).filter(User.email == request.email).first()
    if db_user:
        raise HTTPException(status_code=400, detail="El email ya está registrado")
    
    new_user = User(
        email=request.email,
        password_hash=get_password_hash(request.password),
        role="user",
        is_active=True
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    
    access_token = create_access_token(data={"sub": new_user.email})
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "user": {
            "id": str(new_user.id),
            "email": new_user.email,
            "full_name": request.full_name
        }
    }

@app.post("/login")
async def login(request: LoginRequest, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == request.email).first()
    if not user or not verify_password(request.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Email o contraseña incorrectos")
    
    access_token = create_access_token(data={"sub": user.email})
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "user": {
            "id": str(user.id),
            "email": user.email,
            "full_name": user.email.split("@")[0] # Simple fallback
        }
    }

@app.post("/predict")
async def predict(
    file: UploadFile = File(...),
    age: Optional[str] = Form(None),
    history_melanoma: Optional[str] = Form("false"),
    recent_changes: Optional[str] = Form("false"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    print(f"--- Nueva solicitud de predicción recibida ---")
    print(f"Archivo: {file.filename}, Edad (raw): {age}, Historial (raw): {history_melanoma}")
    
    # Manual conversion to be safer
    try:
        final_age = int(age) if age and str(age).isdigit() else None
        final_history = True if str(history_melanoma).lower() in ["true", "1", "si", "yes", "on"] else False
        final_recent = True if str(recent_changes).lower() in ["true", "1", "si", "yes", "on"] else False
    except Exception as conv_err:
        print(f"Error en conversión de datos: {conv_err}")
        final_age, final_history, final_recent = None, False, False

    if model is None:
        print("Error: El modelo no está cargado.")
        raise HTTPException(status_code=503, detail="Modelo de machine learning no disponible")

    try:
        contents = await file.read()
        
        # Save image to file system
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        safe_name = (file.filename or "image").replace("/", "_").replace("\\", "_")
        image_filename = f"{current_user.id}_{timestamp}_{safe_name}"
        image_path = os.path.join(UPLOAD_DIR, image_filename)
        
        with open(image_path, "wb") as f:
            f.write(contents)

        # Preprocess
        image = Image.open(io.BytesIO(contents)).convert("RGB")
        image_tensor = transform(image).unsqueeze(0).to(device)

        # Inference
        with torch.no_grad():
            outputs = model(image_tensor)
            probabilities = torch.softmax(outputs, dim=1)
            probs_np = probabilities[0].cpu().numpy()

        base_probs = {
            f"{label_map[i]['name']} ({label_map[i]['type']})": float(probs_np[i]) 
            for i in range(len(label_map))
        }

        # Clinical Analysis
        clinical_data = {
            "age": final_age,
            "history_melanoma": final_history,
            "recent_changes": final_recent
        }
        
        screening_result = clinical_engine.evaluate(base_probs, clinical_data, image_tensor)

        # Save to DB (Case, Image, InferenceResult)
        try:
            new_case = Case(
                user_id=current_user.id,
                status="DONE",
                created_at=datetime.utcnow()
            )
            db.add(new_case)
            db.flush() # Get ID

            response = {
                "case_id": new_case.id,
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
            print(f"Predicción guardada en BD para usuario {current_user.id}")
        except Exception as db_error:
            db.rollback()
            print(f"Error al guardar en BD: {str(db_error)}")
            # Even if DB fails, we could return the result, but let's see why it fails
            raise db_error

        return JSONResponse(content=response, status_code=200)

    except Exception as e:
        import traceback
        error_trace = traceback.format_exc()
        print(f"Error en /predict: {str(e)}\n{error_trace}")
        raise HTTPException(status_code=500, detail=f"Error interno: {str(e)}")


@app.get("/predictions")
async def get_predictions(
    query: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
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
        
        if image and inf:
            res_json = inf.result_json
            prediction_text = res_json.get("prediction", "Unknown")
            
            # Apply search filter if query is provided
            if query:
                q = query.lower()
                # Search in prediction name or probabilities names
                found = q in prediction_text.lower()
                if not found:
                    for prob_name in res_json.get("probabilities", {}).keys():
                        if q in prob_name.lower():
                            found = True
                            break
                if not found:
                    continue

            output.append({
                "case_id": case.id,
                "image_path": image.url,
                "prediction": prediction_text,
                "type": res_json.get("type", "Unknown"),
                "probabilities": res_json.get("probabilities", {}),
                "screening": res_json.get("screening", {}),
                "created_at": case.created_at.isoformat(),
                "user_name": str(current_user.email) # Or profile name if joined
            })
            
    return output


@app.get("/reporte/{case_id}/pdf")
async def get_pdf_report(
    case_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    # Fetch case data
    case = db.get(Case, case_id)
    if not case or case.user_id != current_user.id:
        raise HTTPException(status_code=404, detail="Caso no encontrado")
    
    inf = case.inference_results[0] if case.inference_results else None
    if not inf:
        raise HTTPException(status_code=404, detail="Resultado de inferencia no encontrado")
    
    res_json = inf.result_json
    image = case.images[0] if case.images else None
    
    # Create PDF with fpdf2 (supports UTF-8 by default with core fonts if using latin-1 chars, 
    # but let's be safe and use standard fonts)
    pdf = FPDF()
    pdf.add_page()
    
    # Title
    pdf.set_font("helvetica", "B", 16)
    pdf.cell(0, 10, "Informe de Diagnóstico - Melanoma IA", 0, 1, "C")
    pdf.ln(10)
    
    # Case Info
    pdf.set_font("helvetica", "B", 12)
    pdf.cell(0, 10, f"ID del Caso: {case.id}", 0, 1)
    pdf.set_font("helvetica", "", 12)
    pdf.cell(0, 10, f"Fecha: {case.created_at.strftime('%d/%m/%Y %H:%M:%S')}", 0, 1)
    pdf.cell(0, 10, f"Usuario: {current_user.email}", 0, 1)
    pdf.ln(5)
    
    # Prediction Results
    pdf.set_font("helvetica", "B", 14)
    pdf.cell(0, 10, "Resultados del Análisis", 0, 1)
    pdf.set_font("helvetica", "", 12)
    pdf.cell(0, 10, f"Predicción: {res_json.get('prediction', 'N/A')}", 0, 1)
    pdf.cell(0, 10, f"Tipo: {res_json.get('type', 'N/A')}", 0, 1)
    
    screening = res_json.get("screening", {})
    pdf.cell(0, 10, f"Nivel de Riesgo: {'Alto' if screening.get('is_high_risk') else 'Bajo'}", 0, 1)
    pdf.multi_cell(0, 10, f"Acción Recomendada: {screening.get('action', 'N/A')}")
    
    # Flags
    flags = screening.get("flags", [])
    if flags:
        pdf.ln(5)
        pdf.set_font("helvetica", "B", 12)
        pdf.cell(0, 10, "Factores Detectados:", 0, 1)
        pdf.set_font("helvetica", "", 12)
        for flag in flags:
            pdf.cell(0, 10, f"- {flag}", 0, 1)
            
    # Probabilities
    pdf.ln(5)
    pdf.set_font("helvetica", "B", 12)
    pdf.cell(0, 10, "Desglose de Probabilidades:", 0, 1)
    pdf.set_font("helvetica", "", 10)
    probs = res_json.get("probabilities", {})
    for label, prob in sorted(probs.items(), key=lambda x: x[1], reverse=True):
        pdf.cell(0, 8, f"{label}: {prob*100:.2f}%", 0, 1)
    
    # Add Image if exists
    if image:
        img_path = image.url.lstrip("/")
        if os.path.exists(img_path):
            pdf.ln(10)
            pdf.set_font("helvetica", "B", 12)
            pdf.cell(0, 10, "Imagen Analizada:", 0, 1)
            try:
                pdf.image(img_path, w=100)
            except Exception as e:
                pdf.set_font("helvetica", "I", 10)
                pdf.cell(0, 10, f"(No se pudo cargar la imagen: {str(e)})", 0, 1)
    
    # Footer disclaimer
    pdf.ln(20)
    pdf.set_font("helvetica", "I", 8)
    pdf.multi_cell(0, 5, "AVISO LEGAL: Este informe ha sido generado por una Inteligencia Artificial y tiene carácter meramente informativo. No sustituye la opinión de un médico especialista. Por favor, consulte con su dermatólogo.")

    # Return PDF as StreamingResponse
    pdf_bytes = pdf.output() # returns bytes in fpdf2
    
    return StreamingResponse(
        io.BytesIO(pdf_bytes),
        media_type="application/pdf",
        headers={
            "Content-Disposition": f"attachment; filename=Informe_Melanoma_{case_id}.pdf"
        }
    )


@app.get("/profile")
async def get_profile(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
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
    current_user: User = Depends(get_current_user)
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
    current_user: User = Depends(get_current_user)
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
    uvicorn.run(app, host="0.0.0.0", port=8000)
