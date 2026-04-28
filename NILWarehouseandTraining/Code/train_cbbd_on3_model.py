import pandas as pd
import numpy as np
import xgboost as xgb
from sklearn.metrics import mean_absolute_error, r2_score
import sqlite3
import logging
from fuzzywuzzy import process  # Optional fallback if names are slightly off

def execute_cbbd_on3_fusion():
    logging.info("Initializing Final CBBD-On3 Machine Learning Fusion Architecture...")

    # 1. Load the SQLite Pipeline Data
    db_path = 'nil_warehouse.db'
    try:
        conn = sqlite3.connect(db_path)
        
        # Pull the Roster Array
        roster_df = pd.read_sql('SELECT athlete_uuid, canonical_name as Name, school FROM Roster_Dim', conn)
        logging.info(f"Loaded {len(roster_df)} active NCAA athletes from CBBD.")
        
        # Pull Advanced Statistics
        stats_df = pd.read_sql('SELECT athlete_uuid, true_shooting_pct, usage_rate, per FROM Fact_SeasonStats', conn)
        
        # Attempt to pull Wikipedia/Fame Metrics (if populated)
        try:
            attn_df = pd.read_sql('SELECT athlete_uuid, daily_views, sentiment_score FROM Fact_PlayerAttention', conn)
        except Exception:
            attn_df = pd.DataFrame(columns=['athlete_uuid', 'daily_views', 'sentiment_score'])
            
        conn.close()
    except Exception as e:
        logging.error(f"FATAL: Database connection failed. Error: {e}")
        return

    # Merge CBBD Dimensions
    cbbd_df = pd.merge(roster_df, stats_df, on='athlete_uuid', how='inner')
    if not attn_df.empty:
        cbbd_df = pd.merge(cbbd_df, attn_df, on='athlete_uuid', how='left')
    else:
        cbbd_df['daily_views'] = 0.0
        cbbd_df['sentiment_score'] = 0.0

    # 2. Load the On3 Predicted Targets (The Priors)
    try:
        on3_df = pd.read_csv('on3_predicted_market.csv')
        logging.info(f"Loaded pristine {len(on3_df)} Target array from On3.")
    except Exception as e:
        logging.error("Failed to load on3_predicted_market.csv. Make sure the On3 execution script was run!")
        return

    # Standardize string capitalization to aggressively force Entity Matching
    cbbd_df['Name_Key'] = cbbd_df['Name'].str.lower().str.strip()
    on3_df['Name_Key'] = on3_df['Name'].str.lower().str.strip()

    # 3. Perform the Master Merge
    # By executing a LEFT JOIN starting from CBBD, we append the On3 Target values to those who have them
    merged_df = pd.merge(cbbd_df, on3_df[['Name_Key', 'NIL_Valuation']], on='Name_Key', how='left')
    
    # 4. Dimension Sub-setting
    # Training Data = The ~30 College Veterans who mapped perfectly and brought an exact dollar value over
    train_df = merged_df[merged_df['NIL_Valuation'].notna()].copy()
    
    # Test Data = The ~9,900 college players who do not have an On3 market value
    predict_df = merged_df[merged_df['NIL_Valuation'].isna()].copy()
    
    logging.info(f"Algorithm Isolation Complete. Found {len(train_df)} exact matching College Veterans to act as True-Priors.")
    logging.info(f"Algorithm Prediction Volume: {len(predict_df)} total NCAA athletes lacking target numbers.")
    
    if len(train_df) == 0:
        logging.error("CRITICAL ENTITY RESOLUTION FAILURE. 0 On3 athletes matched into the CBBD Database.")
        return

    # 5. Feature Engineering
    features = ['per', 'true_shooting_pct', 'usage_rate', 'daily_views']
    
    # Fill NaN values in features securely so XGBoost doesn't break
    for f in features:
        train_df[f] = pd.to_numeric(train_df[f], errors='coerce').fillna(0.0)
        predict_df[f] = pd.to_numeric(predict_df[f], errors='coerce').fillna(0.0)
        
    X_train = train_df[features]
    y_train = pd.to_numeric(train_df['NIL_Valuation'], errors='coerce')
    X_test = predict_df[features]

    # 6. Execute Artificial Intelligence Engine (XGBoost)
    model = xgb.XGBRegressor(
        n_estimators=100,
        learning_rate=0.05,
        max_depth=3,
        objective='reg:squarederror',
        random_state=42
    )

    logging.info("Deep-Learning the value of CBBD Box Scores against True On3 Subsets...")
    model.fit(X_train, y_train)

    # Sanity Checks
    train_preds = model.predict(X_train)
    r2 = r2_score(y_train, train_preds)
    mae = mean_absolute_error(y_train, train_preds)
    logging.info(f"Model Optimization (R^2): {r2:.3f}")
    logging.info(f"Model USD Deviation (MAE): ${mae:,.2f}")

    # Feature Importance Mapping!
    importances = model.feature_importances_
    logging.info("--- FEATURE GRAVITY ---")
    for fname, imp in zip(features, importances):
        logging.info(f"{fname}: {imp*100:.1f}%")

    # 7. Unleash the Model on the entirety of NCAA Basketball
    logging.info(f"Extrapolating valuations across all {len(predict_df)} remaining active collegiate athletes...")
    predicted_vals = model.predict(X_test)
    predicted_vals = np.maximum(predicted_vals, 0) # No negative contracts
    predict_df['NIL_Valuation'] = np.round(predicted_vals, 2)
    
    # Combine back to form the ultimate Matrix
    final_output = pd.concat([train_df, predict_df], ignore_index=True)
    
    # Sort backwards by valuation to create the Master Global Tracker
    final_output = final_output.sort_values(by='NIL_Valuation', ascending=False)
    
    # Drop messy backend keys
    final_output = final_output.drop(columns=['Name_Key'])
    
    export_loc = 'cbbd_global_nil_market.csv'
    final_output.to_csv(export_loc, index=False)
    logging.info(f"MISSION ACCOMPLISHED. Exported complete National Data map to -> {export_loc}")

if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    execute_cbbd_on3_fusion()
