# api.py
# Run this with: uvicorn api:app --reload

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from clv_predictor import get_customer_clv

# Initialize the FastAPI app
app = FastAPI(
    title="CLV Prediction API",
    description="Predicts Customer Lifetime Value."
)

# Define the structure of the data the API expects (R, F, T, and Monetary Value)
class CLVRequest(BaseModel):
    frequency: int
    recency: float
    T: float
    avg_transaction_value: float
    prediction_months: int = 6 

@app.post("/predict_clv")
def predict_clv(request: CLVRequest):
    """
    Endpoint to calculate the CLV for a new or existing customer.
    R, F, and T must be provided in DAYS.
    """
    
    # Simple validation check
    if request.frequency < 0 or request.recency < 0 or request.T < 0 or request.avg_transaction_value < 0:
         raise HTTPException(status_code=400, detail="All RFT inputs must be non-negative.")
         
    try:
        clv_score = get_customer_clv(
            frequency=request.frequency,
            recency=request.recency,
            T=request.T,
            avg_transaction_value=request.avg_transaction_value,
            months=request.prediction_months
        )
        
        if clv_score == -1.0:
            raise HTTPException(status_code=500, detail="Prediction models failed to load on the server.")

        return {
            "predicted_clv_score": clv_score,
            "prediction_horizon_months": request.prediction_months
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Prediction failed due to internal error: {e}")

@app.get("/")
def read_root():
    return {"status": "CLV API is running"}