# clv_predictor.py

import dill # Must use dill to load the models
import os
import pandas as pd
import numpy as np
from typing import Optional

# --- CONFIGURATION (Must match the training script) ---
MODEL_DIR = 'trained_models'
PREDICTION_MONTHS = 6 
DISCOUNT_RATE = 0.01 

# Initialize fitters as None; they will be loaded on server startup
bgf_loaded = None
ggf_loaded = None

def load_models(model_dir: str):
    """Loads the pre-trained BG/NBD and Gamma-Gamma models using dill."""
    global bgf_loaded, ggf_loaded
    try:
        with open(os.path.join(model_dir, 'bg_nbd_fitter.pkl'), 'rb') as f:
            bgf_loaded = dill.load(f) # <-- Load with dill
        with open(os.path.join(model_dir, 'gamma_gamma_fitter.pkl'), 'rb') as f:
            ggf_loaded = dill.load(f) # <-- Load with dill
        print("Models successfully loaded for prediction.")
    except FileNotFoundError:
        print(f"Error: Model files not found in '{model_dir}'. Run train_model.py first.")
    except Exception as e:
        print(f"Error loading models: {e}")

def get_customer_clv(
    frequency: int, 
    recency: float, 
    T: float, 
    avg_transaction_value: float,
    months: Optional[int] = PREDICTION_MONTHS
) -> float:
    """
    Calculates the Customer Lifetime Value (CLV) for a single customer.
    Inputs are R, F, T in days; Avg_Transaction_Value in currency.
    """
    
    if bgf_loaded is None or ggf_loaded is None:
        return -1.0  # Return an error value if models aren't loaded

    # 1. Package the single customer's data into a DataFrame
    data = {
        'frequency': [frequency], 
        'recency': [recency], 
        'T': [T], 
        'Avg_Transaction_Value': [avg_transaction_value]
    }
    customer_df = pd.DataFrame(data)

    # 2. Use the loaded fitters to calculate CLV
    clv_score = ggf_loaded.customer_lifetime_value(
        bgf_loaded, 
        customer_df['frequency'], 
        customer_df['recency'], 
        customer_df['T'],
        customer_df['Avg_Transaction_Value'],
        time=months,
        freq='D', # R, F, T were calculated in days during training
        discount_rate=DISCOUNT_RATE
    ).iloc[0] 
    
    # 3. Predict the number of future purchases (Optional but useful info)
    # future_purchases = bgf_loaded.conditional_expected_number_of_purchases_up_to_time(
    #     months * (365.25 / 12), frequency, recency, T
    # )
    
    return round(clv_score, 2)

# Load models immediately when this module is imported
load_models(MODEL_DIR)