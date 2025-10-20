# Churn Prediction API

FastAPI service for predicting customer churn using the trained decision tree model.

## Quick Start

From the project root directory:

```bash
docker-compose -f app/docker-compose.yml up --build
```

The API will be available at http://localhost:8000

## API Documentation

- **Interactive docs**: http://localhost:8000/docs
- **Prediction endpoint**: POST http://localhost:8000/predict

## Example Request

```bash
curl -X POST "http://localhost:8000/predict" \
  -H "Content-Type: application/json" \
  -d '{
    "gender": "Male",
    "SeniorCitizen": 0,
    "Partner": "Yes",
    "Dependents": "No",
    "tenure": 12,
    "PhoneService": "Yes",
    "MultipleLines": "No",
    "InternetService": "DSL",
    "OnlineSecurity": "Yes",
    "OnlineBackup": "No",
    "DeviceProtection": "No",
    "TechSupport": "No",
    "StreamingTV": "No",
    "StreamingMovies": "No",
    "Contract": "Month-to-month",
    "PaperlessBilling": "Yes",
    "PaymentMethod": "Electronic check",
    "MonthlyCharges": 50.5,
    "TotalCharges": 606.0
  }'
```

## Stop the Service

```bash
docker-compose -f app/docker-compose.yml down
```
