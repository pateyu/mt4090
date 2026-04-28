import pandas as pd
import numpy as np
import xgboost as xgb
from sklearn.model_selection import train_test_split
from sklearn.metrics import make_scorer, precision_score, recall_score, f1_score, roc_auc_score
import json

import glob

def load_data():
    dfs = []
    # Find all CSV files in the data directory dynamically
    csv_files = glob.glob('data/barttorvik_*.csv')
    for file in csv_files:
        df = pd.read_csv(file)
        dfs.append(df[['pid', 'player_name', 'team', 'year', 'games', 'usg_pct', 'ts_pct', 'porpag', 'ppg']])
    
    # Standardize column name to 'name' for backwards compatibility
    df_all = pd.concat(dfs, ignore_index=True)
    return df_all.rename(columns={'player_name': 'name'})

def build_labels(df):
    """
    Creates binary transfer label for year N based on year N+1.
    1 if player plays on a different team in N+1.
    0 if player plays on the same team in N+1.
    Drop players who don't play in N+1 (graduated/quit/transferred down).
    """
    # Sort by player and year
    df = df.sort_values(['pid', 'year']).reset_index(drop=True)
    
    # Filter for players who played at least 5 games and 5 MPG to reduce noise
    df = df[(df['games'] >= 5) & (df['mpg'] >= 5.0)].copy()
    
    # We want to look ahead 1 year
    # Merge df with itself shifted by 1 year
    df_next = df[['pid', 'year', 'team']].copy()
    df_next['year'] = df_next['year'] - 1  # Shift year back to merge with current year
    df_next = df_next.rename(columns={'team': 'team_next'})
    
    merged = pd.merge(df, df_next, on=['pid', 'year'], how='left')
    
    # Drop rows where we don't know the next year outcome
    labeled = merged.dropna(subset=['team_next']).copy()
    
    # Label
    labeled['transferred'] = (labeled['team'] != labeled['team_next']).astype(int)
    
    return labeled

def train_model():
    print("Loading data...")
    df = load_data()
    print(f"Total rows loaded: {len(df)}")
    
    print("Building labels...")
    labeled = build_labels(df)
    
    print(f"Total labeled examples: {len(labeled)}")
    print(f"Transfers (1): {labeled['transferred'].sum()}")
    print(f"Stays (0): {len(labeled) - labeled['transferred'].sum()}")
    
    if len(labeled) < 100:
        print("Not enough data to train!")
        return
        
    features = ['usg_pct', 'ts_pct', 'porpag', 'ppg']
    X = labeled[features]
    y = labeled['transferred']
    
    # Fill NAs
    X = X.fillna(0)
    
    # Split
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)
    
    scale_pos_weight = (len(y_train) - y_train.sum()) / y_train.sum()
    
    # Train XGBoost
    print("Training XGBoost Classifier...")
    model = xgb.XGBClassifier(
        n_estimators=100,
        max_depth=4,
        learning_rate=0.05,
        scale_pos_weight=scale_pos_weight,  # Handle class imbalance explicitly
        random_state=42,
        eval_metric='auc'
    )
    
    model.fit(X_train, y_train)
    
    # Evaluate
    preds = model.predict(X_test)
    probs = model.predict_proba(X_test)[:, 1]
    
    print("\n--- TEST SET EVALUATION ---")
    print(f"ROC-AUC:   {roc_auc_score(y_test, probs):.3f}")
    print(f"Precision: {precision_score(y_test, preds):.3f}")
    print(f"Recall:    {recall_score(y_test, preds):.3f}")
    print(f"F1 Score:  {f1_score(y_test, preds):.3f}")
    
    # Feature Importance
    print("\n--- FEATURE IMPORTANCE ---")
    for fname, imp in zip(features, model.feature_importances_):
        print(f"{fname:10}: {imp:.3f}")
        
    # Export Model
    out_path = 'portal_xgboost.json'
    model.save_model(out_path)
    print(f"\nModel exported to {out_path}")

if __name__ == '__main__':
    train_model()
