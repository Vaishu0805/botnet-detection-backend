from fastapi import FastAPI, UploadFile, File, Header, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import pandas as pd
import joblib

# (Optional DB – keep if you implemented Phase 5.2)
from db import SessionLocal, AnalysisResult

# ---------------------------
# App & Config
# ---------------------------
app = FastAPI(title="Botnet Detection API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

API_KEY = "secret123"  # change if you want

# ---------------------------
# Load ML artifacts
# ---------------------------
model = joblib.load("botnet_rf_model.pkl")
scaler = joblib.load("scaler.pkl")

FEATURES = [
    'dur', 'sbytes', 'dbytes', 'spkts', 'dpkts',
    'ct_src_dport_ltm', 'ct_dst_sport_ltm'
]

# ---------------------------
# Health check
# ---------------------------
@app.get("/")
def health_check():
    return {"status": "API is running ✅"}

# ---------------------------
# Prediction endpoint (Auth + Logic)
# ---------------------------
@app.post("/predict")
async def predict(
    file: UploadFile = File(...),
    x_api_key: str = Header(None)
):
    # ---- Step 3: Auth ----
    if x_api_key != API_KEY:
        raise HTTPException(status_code=401, detail="Unauthorized")

    # ---- Step 4: Prediction Logic ----
    df = pd.read_csv(file.file)

    # Ensure required features exist
    missing = [c for c in FEATURES if c not in df.columns]
    if missing:
        raise HTTPException(
            status_code=400,
            detail=f"Missing required columns: {missing}"
        )

    X = df[FEATURES].copy()
    X_scaled = scaler.transform(X)

    preds = model.predict(X_scaled)
    probs = model.predict_proba(X_scaled)[:, 1]  # probability of malicious

    malicious = int((preds == 1).sum())
    normal = int((preds == 0).sum())

    result_rows = []
    for i in range(len(preds)):
        result_rows.append({
            "row": int(i),
            "prediction": int(preds[i]),      # 0 normal, 1 malicious
            "confidence": float(probs[i])     # confidence of malicious
        })

    # ---- Optional: Save to DB (Phase 5.2) ----
    try:
        db = SessionLocal()
        db.add(AnalysisResult(
            filename=file.filename,
            total_flows=len(preds),
            normal=normal,
            malicious=malicious
        ))
        db.commit()
        db.close()
    except Exception:
        pass  # if DB not set up, ignore

    return {
        "total_flows": len(preds),
        "normal": normal,
        "malicious": malicious,
        "rows": result_rows[:200]  # limit rows for UI
    }