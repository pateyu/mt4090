import sqlite3
import pandas as pd
import os
import uuid

DB_PATH = os.path.join(os.path.dirname(__file__), "..", "NILWarehouseandTraining", "Code", "nil_warehouse.db")
CSV_PATH = os.path.join(os.path.dirname(__file__), "data", "barttorvik_2026.csv")
SEASON = 2026

COLUMN_HEADERS = [
    "player_name", "team", "conf", "games", "mpg",
    "porpag", "adjoe", "oreb_pct", "dreb_pct", "ast_pct",
    "to_pct", "stl_pct", "blk_pct", "two_fgm", "two_fga",
    "two_fgpct", "three_fgm", "three_fga", "three_fgpct",
    "ftm", "fta", "ft_pct", "pts", "drtg",
    "adrtg", "dporpag", "stops", "bpm", "obpm",
    "dbpm", "gbpm", "mp", "year", "pid",
    "ht", "wt", "num", "class_year", "pos",
    "team_id", "type", "rec"
]

def ingest_barttorvik_2026():
    print(f"Ingesting {CSV_PATH}...")
    if not os.path.exists(CSV_PATH):
        print(f"Error: {CSV_PATH} not found.")
        return

    df = pd.read_csv(CSV_PATH, names=COLUMN_HEADERS)
    
    # Basic cleaning
    df['games'] = pd.to_numeric(df['games'], errors='coerce').fillna(1)
    df['pts'] = pd.to_numeric(df['pts'], errors='coerce').fillna(0)
    df['fta'] = pd.to_numeric(df['fta'], errors='coerce').fillna(0)
    df['two_fga'] = pd.to_numeric(df['two_fga'], errors='coerce').fillna(0)
    df['three_fga'] = pd.to_numeric(df['three_fga'], errors='coerce').fillna(0)
    
    # Calculate derived stats
    df['ppg'] = (df['pts'] / df['games']).round(1)
    
    # TS% = Pts / (2 * (FGA + 0.44 * FTA))
    df['fga'] = df['two_fga'] + df['three_fga']
    df['ts_pct'] = (df['pts'] / (2 * (df['fga'] + 0.44 * df['fta'])) * 100).round(1)
    df['ts_pct'] = df['ts_pct'].fillna(0)
    
    # Usage proxy (using adjoe/porpag relationship or just a default for now if not in CSV)
    # Barttorvik endpoint doesn't return raw Usage in this JSON, 
    # so we'll set it to a placeholder or estimate if needed. 
    # For now, let's just use 20.0 as a safe default if we can't calculate it.
    df['usage_rate'] = 20.0 

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    print(f"Adding {len(df)} records to {DB_PATH} for season {SEASON}...")
    
    inserted = 0
    for _, row in df.iterrows():
        name = row['player_name']
        team = row['team']
        if pd.isna(name) or pd.isna(team): continue
        
        # Consistent UUID generation with CBB script
        athlete_uuid = str(uuid.uuid5(uuid.NAMESPACE_OID, str(name) + str(team)))
        
        # Insert or ignore Roster_Dim
        cursor.execute('''
            INSERT OR IGNORE INTO Roster_Dim (athlete_uuid, canonical_name, school)
            VALUES (?, ?, ?)
        ''', (athlete_uuid, name, team))
        
        # Insert Section Stats
        # We use INSERT OR REPLACE to update if the athlete/season already exists (if we had a unique constraint)
        # But Fact_SeasonStats doesn't have a unique constraint on (athlete_uuid, season).
        # We should probably clear existing 2026 data first to avoid duplicates.
        
        cursor.execute('''
            INSERT INTO Fact_SeasonStats (athlete_uuid, season, true_shooting_pct, usage_rate, per, points_per_game, source)
            VALUES (?, ?, ?, ?, ?, ?, 'BarttorvikCSV')
        ''', (athlete_uuid, SEASON, row['ts_pct'], row['usage_rate'], row['porpag'], row['ppg']))
        
        inserted += 1
        if inserted % 2000 == 0:
            print(f"  ... {inserted} players processed")
            
    conn.commit()
    conn.close()
    print(f"Successfully ingested {inserted} 2026 records from Barttorvik CSV.")

if __name__ == "__main__":
    # Clear existing 2026 Barttorvik data to avoid duplicates
    conn = sqlite3.connect(DB_PATH)
    conn.execute("DELETE FROM Fact_SeasonStats WHERE season = 2026 AND source = 'BarttorvikCSV'")
    conn.commit()
    conn.close()
    
    ingest_barttorvik_2026()
