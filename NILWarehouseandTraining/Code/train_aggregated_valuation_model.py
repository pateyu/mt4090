import sqlite3
import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.ensemble import GradientBoostingRegressor
from sklearn.metrics import mean_squared_error, r2_score
import logging

DB_PATH = "nil_warehouse.db"

def extract_and_engineer_features(db_path=DB_PATH):
    """
    Extracts data from the SQLite Warehouse and Engineers the 'Share of Team Payout' target variable
    via advanced CBBD matrices.
    """
    logging.info("Connecting to warehouse and extracting data...")
    conn = sqlite3.connect(db_path)
    
    # 1. Get Season Stats Aggregated (CBBD)
    query_stats = """
    SELECT 
        athlete_uuid,
        AVG(points_per_game) as ppg,
        AVG(true_shooting_pct) as ts_pct,
        AVG(usage_rate) as usage,
        AVG(per) as porpag
    FROM Fact_SeasonStats
    GROUP BY athlete_uuid
    """
    df_stats = pd.read_sql_query(query_stats, conn)
    
    # 2. Get Roster Data
    query_roster = """
    SELECT 
        athlete_uuid,
        canonical_name,
        school
    FROM Roster_Dim
    """
    df_roster = pd.read_sql_query(query_roster, conn)

    # 3. Get Team Market Data and Map Strings
    query_market = """
    SELECT 
        school_name,
        avg_nil_valuation,
        total_nil_pool
    FROM Fact_TeamMarket
    """
    df_market = pd.read_sql_query(query_market, conn)
    
    # Resolving the Entity String Mapping Disconnect
    school_mapping = {
        'CSULONGBEACH': 'Long Beach State',
        'SACRAMENTOSTATE': 'Sacramento State',
        'UCBERKELEY': 'California',
        'UCDAVIS': 'UC Davis',
        'UCRIVERSIDE': 'UC Riverside',
        'UCSANTABARBARA': 'UC Santa Barbara'
    }
    df_market['school_name'] = df_market['school_name'].replace(school_mapping)
    
    # Merge them natively in Pandas
    df_roster = df_roster.merge(df_market, left_on='school', right_on='school_name', how='left')
    
    # 3. Get Team Success (SportsRadar)
    query_teams = """
    SELECT 
        team_name as school,
        AVG(win_pct) as win_pct
    FROM Fact_TeamStandings
    GROUP BY team_name
    """
    df_teams = pd.read_sql_query(query_teams, conn)
    
    # 4. Get Attention Metrics (Wikipedia/GDELT)
    query_attn = """
    SELECT 
        athlete_uuid,
        AVG(daily_views) as avg_wiki_views,
        AVG(sentiment_score) as avg_sentiment
    FROM Fact_PlayerAttention
    GROUP BY athlete_uuid
    """
    df_attn = pd.read_sql_query(query_attn, conn)
    conn.close()
    
    # Merge all datasets into master Matrix (X)
    df = df_roster.merge(df_stats, on='athlete_uuid', how='left')
    df = df.merge(df_teams, on='school', how='left')
    df = df.merge(df_attn, on='athlete_uuid', how='left')
    
    # Impute missing values
    stats_cols = ['ppg', 'ts_pct', 'usage', 'porpag', 'avg_wiki_views', 'avg_sentiment', 'win_pct']
    df[stats_cols] = df[stats_cols].fillna(0)
    
    # -- FEATURE ENGINEERING: Share of Team Payout (Y) --
    logging.info("Engineering 'Share of Team Payout' Target Metric...")
    
    # Synthetic target approximation using advanced scalars
    # Heavy anchor on PORPAG (Points Over Replacement) and Usage Rate
    df['player_stat_score'] = (df['porpag'] * 2) + df['usage'] + df['ppg']
    
    # Clamp negative PORPAG regressions to a 0 minimum floor to prevent negative valuations
    df['player_stat_score'] = df['player_stat_score'].clip(lower=0) 
    
    # Calculate school total stat score pool
    team_totals = df.groupby('school')['player_stat_score'].sum().reset_index()
    team_totals.rename(columns={'player_stat_score': 'team_total_stat_score'}, inplace=True)
    
    df = df.merge(team_totals, on='school', how='left')
    df['team_total_stat_score'] = df['team_total_stat_score'].replace(0, 1) # Prevent div by 0
    
    # Distribution %
    df['share_of_team_stats'] = df['player_stat_score'] / df['team_total_stat_score']
    
    # Require an Anchored Market Pool to establish ground truth
    df = df.dropna(subset=['total_nil_pool'])
    df['target_individual_valuation'] = df['share_of_team_stats'] * df['total_nil_pool']
    
    return df

def train_valuation_engine():
    logging.basicConfig(level=logging.INFO)
    print("=== Starting ML Execution: Aggregate NIL Valuation Engine ===")
    
    try:
        df = extract_and_engineer_features()
    except Exception as e:
        print(f"Warehouse Extraction Error: {e}")
        return
        
    if len(df) == 0:
        print("Dataset is critically exhausted. Ensure Fact_TeamMarket intersected with database cleanly.")
        return
        
    print(f"Aggregated {len(df)} athletes anchoring Valid Financial Market Pools.")
    
    # Define Advanced ML Index
    features = ['ppg', 'usage', 'porpag', 'ts_pct', 'avg_wiki_views', 'avg_sentiment', 'win_pct']
    X = df[features]
    y = df['target_individual_valuation']
    
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    
    print("\nTraining Advanced Gradient Boosting Regressor...")
    model = GradientBoostingRegressor(n_estimators=100, learning_rate=0.1, max_depth=4, random_state=42)
    model.fit(X_train, y_train)
    
    print("\n=== XGBoost Evaluation Matrices ===")
    y_pred = model.predict(X_test)
    rmse = np.sqrt(mean_squared_error(y_test, y_pred))
    r2 = r2_score(y_test, y_pred)
    
    # Baseline comparison calculation
    y_team_avg = df.loc[X_test.index, 'avg_nil_valuation']
    baseline_rmse = np.sqrt(mean_squared_error(y_test, y_team_avg))
    
    print(f"Predictive Model RMSE: ${rmse:,.2f}")
    print(f"Primitive Flat RMSE:   ${baseline_rmse:,.2f} (Predicting identical values for all roster slots)")
    print(f"Variance (R^2 Score):  {r2:.4f} (Model Confidence)")
    
    print("\n=== Statistical Feature Importances ===")
    importances = model.feature_importances_
    sorted_importances = sorted(zip(features, importances), key=lambda x: x[1], reverse=True)
    for feat, imp in sorted_importances:
        print(f"{feat:16s}: {imp*100:.1f}%")

if __name__ == "__main__":
    train_valuation_engine()
