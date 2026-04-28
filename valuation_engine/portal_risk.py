import pandas as pd
import numpy as np
import xgboost as xgb
import os

MODEL_PATH = os.path.join(os.path.dirname(__file__), 'portal_xgboost.json')

def calculate_portal_risk(swv_df):
    """
    Calculates transfer portal risk (0-100%).
    Phase 2: Uses the XGBoost ML classifier if available.
    Fallback: Rule-based heuristic (Phase 1).
    """
    if len(swv_df) == 0:
        swv_df['portal_risk_pct'] = 0.0
        return swv_df
        
    try:
        # Attempt ML Prediction
        model = xgb.XGBClassifier()
        model.load_model(MODEL_PATH)
        
        # Prepare features exactly as trained
        ml_features = swv_df[['usage_rate', 'ts_pct', 'porpag', 'points_per_game']].copy()
        ml_features.columns = ['usg_pct', 'ts_pct', 'porpag', 'ppg']
        ml_features = ml_features.fillna(0)
        
        # Predict probability of transfer (Class 1)
        probs = model.predict_proba(ml_features)[:, 1]
        
        # Scale to 0-100% and round
        swv_df['portal_risk_pct'] = (probs * 100).round(1)
        
    except Exception as e:
        print(f"ML Model fallback (heuristic used): {e}")
        # Phase 1 Heuristic Fallback
        def get_risk(row):
            base_risk = 5.0
            if row['swv'] > 90: base_risk += 35
            elif row['swv'] > 80: base_risk += 20
            elif row['swv'] > 65: base_risk += 10
                
            if row['swv'] > 75 and row.get('win_pct', 0.5) < 0.45:
                base_risk += 30
                
            if row['swv'] > 60 and row['ts_pct'] < 0.50:
                base_risk += 15
                
            risk = min(base_risk + (row['porpag'] * 3.0), 99.0)
            return max(risk, 1.0)
            
        swv_df['portal_risk_pct'] = swv_df.apply(get_risk, axis=1).round(1)
    
    return swv_df
