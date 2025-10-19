import os
import sys

from fastapi import FastAPI
from pydantic import BaseModel
import pandas as pd
import joblib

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

@app.post("/predict")
def predict(data: Input):
    df = pd.DataFrame([data.model_dump()])
    pred = model.predict(df)[0]
    churn_label = "Yes" if pred == 1 else "No"
    return {"churn_prediction": churn_label}
