import pandas as pd
import numpy as np
import xgboost as xgb
from sklearn.metrics import mean_absolute_error, r2_score
import logging

def execute_on3_predictions():
    # 1. Load the Aggregated CSV Payload
    logging.info("Initializing Data Load from 'on3_market_deals.csv'...")
    try:
        df = pd.read_csv('on3_market_deals.csv')
    except Exception as e:
        logging.error(f"Failed to find CSV file. Make sure the scraper deployed properly. Error: {e}")
        return

    # 2. Pure Data Engineering
    # Coerce empty rating strings to NaN, then fill with the lowest baseline (e.g., 80)
    df['Rating'] = pd.to_numeric(df['Rating'], errors='coerce').fillna(80.0)
    df['Total_Followers'] = pd.to_numeric(df['Total_Followers'], errors='coerce').fillna(0)

    # 3. Dimensional Sub-setting (Isolate the clean Y-Targets from the LOCKED testing array)
    train_idx = df['NIL_Valuation'] != 'LOCKED'
    test_idx = df['NIL_Valuation'] == 'LOCKED'

    train_df = df[train_idx].copy()
    test_df = df[test_idx].copy()

    # Safely convert the true-dollar targets to integers
    train_df['NIL_Valuation'] = pd.to_numeric(train_df['NIL_Valuation'], errors='coerce')

    # Drop any stragglers that didn't parse clean mathematically
    train_df = train_df.dropna(subset=['NIL_Valuation'])

    if len(train_df) == 0:
        logging.error("No pristine Y-Targets detected. Model cannot initialize.")
        return

    logging.info(f"Isolated {len(train_df)} Pristine Targets for Training.")
    logging.info(f"Isolated {len(test_df)} LOCKED Athletes for Prediction Mapping.")

    # 4. Feature Selection
    features = ['Rating', 'Total_Followers']
    X_train = train_df[features]
    y_train = train_df['NIL_Valuation']
    X_test = test_df[features]

    # 5. Algorithm Architecture (XGBoost)
    model = xgb.XGBRegressor(
        n_estimators=100,
        learning_rate=0.05,
        max_depth=3,
        objective='reg:squarederror',
        random_state=42
    )

    # 6. Fit the Engine to the 19 Pristine Cases
    logging.info("Training XGBoost Regressor on Pristine On3 Subset...")
    model.fit(X_train, y_train)

    # Score against itself purely for sanity checking (Warning: It perfectly overfits small subsets)
    train_preds = model.predict(X_train)
    r2 = r2_score(y_train, train_preds)
    mae = mean_absolute_error(y_train, train_preds)
    logging.info(f"Training R-Squared Fit: {r2:.3f}")
    logging.info(f"Training Mean Absolute Error: ${mae:,.2f}")

    # 7. Predict the Output for the 81 Locked Athletes
    if len(X_test) > 0:
        logging.info("Unleashing model predictions against the 81 LOCKED High School Athletes...")
        predictions = model.predict(X_test)
        
        # Prevent the AI from accidentally predicting a negative contract
        predictions = np.maximum(predictions, 0)
        
        # Inject predictions back into the original array
        test_df.loc[:, 'NIL_Valuation'] = np.round(predictions, 2)

    # 8. Re-Merge and Export the Synthesized Matrix
    final_df = pd.concat([train_df, test_df], ignore_index=True)
    
    # Sort backwards by valuation to recreate the perfect Top 100 List
    final_df = final_df.sort_values(by='NIL_Valuation', ascending=False)
    
    output_path = 'on3_predicted_market.csv'
    final_df.to_csv(output_path, index=False)
    logging.info(f"BOOM. Complete predicted 100-athlete market matrix cleanly exported to: {output_path}")

if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    execute_on3_predictions()
