# train_model.py

import pandas as pd
import numpy as np
import dill  # <-- REPLACEMENT FOR PICKLE
import os
from lifetimes import BetaGeoFitter
from lifetimes import GammaGammaFitter
from lifetimes.utils import summary_data_from_transaction_data
from datetime import datetime

# --- CONFIGURATION ---
DATA_FILE = 'online_retail.csv'
MODEL_DIR = 'trained_models'
TODAY_DATE = datetime(2011, 12, 10) 
DISCOUNT_RATE = 0.01 
# We can now revert penalizer_coef back to 0.0 if desired, but 0.001 is safer.
PENALIZER_COEF = 0.001 


# --- 1. DATA PREPARATION AND CLEANING ---

def load_and_clean_data(file_path):
    print(f"Loading and cleaning data from {file_path}...")
    
    data = pd.read_csv(file_path, encoding='unicode_escape')
    print(f"Rows after initial load: {len(data)}")

    data.rename(columns={
        'Customer ID': 'CustomerID', 
        'Unit Price': 'UnitPrice' 
    }, inplace=True)
    
    data.dropna(subset=['CustomerID'], inplace=True)
    data['CustomerID'] = data['CustomerID'].astype(int) 
    print(f"Rows after dropping NaNs/converting ID: {len(data)}")

    # FIX: Correct date conversion format: %m/%d/%y %H:%M
    try:
        data['InvoiceDate'] = pd.to_datetime(data['InvoiceDate'], format='%m/%d/%y %H:%M', errors='coerce')
    except Exception as e:
        print(f"Warning: Date parsing failed. Falling back to automatic inference. Error: {e}")
        data['InvoiceDate'] = pd.to_datetime(data['InvoiceDate'], errors='coerce')

    data.dropna(subset=['InvoiceDate'], inplace=True)
    print(f"Rows after date conversion and dropping NaT: {len(data)}")
    
    data = data[(data['Quantity'] > 0) & (data['UnitPrice'] > 0)]
    data = data[~data['InvoiceNo'].astype(str).str.startswith('C')]
    data['TotalPrice'] = data['Quantity'] * data['UnitPrice']
    print(f"Rows after filtering negatives/returns: {len(data)}")
    
    if data.empty:
        print("\n🚨 ERROR: Cleaned transaction data is empty.")
        return None

    return data

# --- 2. RFT SUMMARY CALCULATION ---

def calculate_rft_summary(data):
    if data is None: return None

    clv_df = summary_data_from_transaction_data(
        data, 'CustomerID', 'InvoiceDate', monetary_value_col='TotalPrice', freq='D', 
        observation_period_end=TODAY_DATE
    )
    
    if clv_df.empty:
        print("\n🚨 ERROR: RFT summary is empty.")
        return None

    clv_df_final = clv_df[clv_df['frequency'] > 0].copy()
    
    if clv_df_final.empty:
        print("\n⚠️ WARNING: DataFrame is empty after filtering for repeat buyers.")
        return None
    
    clv_df_final['Avg_Transaction_Value'] = clv_df_final['monetary_value'] / clv_df_final['frequency']
    clv_df_final.rename(columns={'monetary_value': 'Total_Monetary_Value'}, inplace=True)
    
    return clv_df_final[['frequency', 'recency', 'T', 'Avg_Transaction_Value']]

# --- 3. MODEL FITTING AND SAVING ---

def fit_and_save_models(clv_df, model_dir):
    
    print("Fitting BG/NBD Model...")
    bgf = BetaGeoFitter(penalizer_coef=PENALIZER_COEF) 
    bgf.fit(clv_df['frequency'], clv_df['recency'], clv_df['T'])

    print("Fitting Gamma-Gamma Model...")
    ggf = GammaGammaFitter(penalizer_coef=PENALIZER_COEF) 
    ggf.fit(clv_df['frequency'], clv_df['Avg_Transaction_Value'])

    # Save models using dill (FIX for pickling error)
    os.makedirs(model_dir, exist_ok=True)
    with open(os.path.join(model_dir, 'bg_nbd_fitter.pkl'), 'wb') as f:
        dill.dump(bgf, f)  # <-- Use dill.dump
    with open(os.path.join(model_dir, 'gamma_gamma_fitter.pkl'), 'wb') as f:
        dill.dump(ggf, f)  # <-- Use dill.dump
    
    print(f"\n✅ Models successfully trained and saved to the '{model_dir}' directory.")
    
    return bgf, ggf


if __name__ == '__main__':
    data = load_and_clean_data(DATA_FILE)
    
    if data is not None:
        clv_df_final = calculate_rft_summary(data)
        
        if clv_df_final is not None and not clv_df_final.empty:
            fit_and_save_models(clv_df_final, MODEL_DIR)
        else:
            print("Training aborted due to insufficient customer data.")