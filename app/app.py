import os
import sys

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel
import pandas as pd
import joblib
from fastapi.middleware.cors import CORSMiddleware

# from src.data_preprocessing import preprocess

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.append(BASE_DIR)

model = joblib.load(os.path.join(BASE_DIR, "models/decision_tree.pkl"))




# for validation
class Input(BaseModel):
    gender: str
    SeniorCitizen: int
    Partner: str
    Dependents: str
    tenure: int
    PhoneService: str
    MultipleLines: str
    InternetService: str
    OnlineSecurity: str
    OnlineBackup: str
    DeviceProtection: str
    TechSupport: str
    StreamingTV: str
    StreamingMovies: str
    Contract: str
    PaperlessBilling: str
    PaymentMethod: str
    MonthlyCharges: float
    TotalCharges: float

app = FastAPI()

# for the website
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)

# Mount static files (CSS, JS)
app.mount("/static", StaticFiles(directory=os.path.join(BASE_DIR, "app/webpage")), name="static")

# Serve the HTML page at root
@app.get("/")
def read_root():
    return FileResponse(os.path.join(BASE_DIR, "app/webpage/html.html"))

@app.post("/predict")
def predict(data: Input):
    df = pd.DataFrame([data.model_dump()])
    # new_data = preprocess(df)
    prediction = model.predict(df)
    churn_label = "Yes" if prediction[0] == 1 else "No"
    return {"churn_prediction": churn_label}
