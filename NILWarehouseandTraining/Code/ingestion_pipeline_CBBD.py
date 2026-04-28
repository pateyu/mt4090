import sqlite3
import json
import logging
from datetime import datetime, timedelta
import os
import requests
import uuid
import time
import pandas as pd

try:
    from rapidfuzz import process, fuzz
except ImportError:
    logging.warning("rapidfuzz not installed. Fuzzy matching will degrade to exact match.")
    process = None
    fuzz = None

DB_PATH = "nil_warehouse.db"
CURRENT_SEASON = 2026

def setup_warehouse(db_path=DB_PATH):
    """Initializes the SQLite warehouse schemas."""
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    cursor.execute('''
    CREATE TABLE IF NOT EXISTS Roster_Dim (
        athlete_uuid TEXT PRIMARY KEY, 
        canonical_name TEXT,
        school TEXT,
        espn_id TEXT,
        ncaa_id TEXT,
        wiki_title TEXT
    )''')

    cursor.execute('''
    CREATE TABLE IF NOT EXISTS Fact_SeasonStats (
        athlete_uuid TEXT,
        season INTEGER,
        true_shooting_pct REAL,
        usage_rate REAL,
        per REAL,
        points_per_game REAL,
        source TEXT,
        FOREIGN KEY(athlete_uuid) REFERENCES Roster_Dim(athlete_uuid)
    )''')

    cursor.execute('''
    CREATE TABLE IF NOT EXISTS Fact_NILMarket (
        athlete_uuid TEXT,
        source TEXT,
        valuation REAL,
        valuation_type TEXT,
        recorded_date DATE,
        FOREIGN KEY(athlete_uuid) REFERENCES Roster_Dim(athlete_uuid)
    )''')

    cursor.execute('''
    CREATE TABLE IF NOT EXISTS Fact_PlayerAttention (
        athlete_uuid TEXT,
        daily_views INTEGER,
        sentiment_score REAL,
        recorded_date DATE,
        FOREIGN KEY(athlete_uuid) REFERENCES Roster_Dim(athlete_uuid)
    )''')

    cursor.execute('''
    CREATE TABLE IF NOT EXISTS Fact_TeamMarket (
        school_name TEXT PRIMARY KEY,
        sport TEXT,
        avg_nil_valuation REAL,
        total_nil_pool REAL,
        total_deals INTEGER
    )''')
    
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS Fact_TeamStandings (
        team_uuid TEXT PRIMARY KEY,
        team_name TEXT,
        wins INTEGER,
        losses INTEGER,
        win_pct REAL,
        season INTEGER
    )''')

    conn.commit()
    conn.close()

def fuzzy_match_athlete(athlete_name, roster_names, threshold=85):
    """Uses RapidFuzz to resolve entity variations across datasets."""
    if not process:
        return athlete_name if athlete_name in roster_names else None
    match = process.extractOne(athlete_name, roster_names, scorer=fuzz.WRatio)
    if match and match[1] >= threshold:
        return match[0]
    return None

def ingest_static_nil(db_path=DB_PATH):
    """Loads Dryad/Calmatters CSV data into Fact_NILMarket & Fact_TeamMarket."""
    logging.info("Ingesting static NIL priors (Dryad/CalMatters)...")
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    calmatters_dir = '../data-nil-deals-main/data/'
    if os.path.exists(calmatters_dir):
        for file in os.listdir(calmatters_dir):
            if not file.endswith('.csv'): continue
            school_name = file.replace('.csv', '').replace('1', '').replace('2', '').replace('3', '')
            try:
                df = pd.read_csv(os.path.join(calmatters_dir, file))
                sport_cols = [c for c in df.columns if 'sport' in c.lower()]
                cost_cols = [c for c in df.columns if 'cost' in c.lower() or 'amount' in c.lower()]
                
                if cost_cols:
                    cost_col = cost_cols[0]
                    df[cost_col] = df[cost_col].astype(str).str.replace('$', '').str.replace(',', '')
                    df[cost_col] = pd.to_numeric(df[cost_col], errors='coerce')
                    
                    if sport_cols:
                        sport_col = sport_cols[0]
                        basket_df = df[df[sport_col].astype(str).str.contains('Basketball', case=False, na=False)]
                    else:
                        basket_df = df
                    
                    valid_deals = basket_df.dropna(subset=[cost_col])
                    if len(valid_deals) > 0:
                        total_payout = valid_deals[cost_col].sum()
                        avg_payout = valid_deals[cost_col].mean()
                        cursor.execute('''
                            INSERT OR REPLACE INTO Fact_TeamMarket (school_name, sport, avg_nil_valuation, total_nil_pool, total_deals)
                            VALUES (?, ?, ?, ?, ?)
                        ''', (school_name.upper(), "Basketball", avg_payout, total_payout, len(valid_deals)))
            except Exception as e:
                logging.warning(f"Failed parsing {file} for team market stats: {e}")
                
    dryad_path = '../dryaddata/AthleteDataforDryad.csv'
    try:
        df_dryad = pd.read_csv(dryad_path, encoding='unicode_escape')
        df_dryad['LOApp'] = pd.to_numeric(df_dryad.get('LOApp', ''), errors='coerce')
        for _, row in df_dryad.dropna(subset=['LOApp']).iterrows():
            cursor.execute('''
                INSERT INTO Fact_NILMarket (athlete_uuid, source, valuation, valuation_type)
                VALUES (?, ?, ?, ?)
            ''', ('DRYAD_ANON', 'Dryad', row['LOApp'], 'Appraisal'))
    except Exception as e:
        logging.error(f"Failed handling Dryad: {e}")
        
    conn.commit()
    conn.close()

def ingest_cbbd_season_stats(db_path=DB_PATH):
    """Hits the CBBD /players/seasonStats API to gather D1 seasonal metrics."""
    logging.info("Fetching entire D1 Season Stats from CBBD...")
    
    api_key = os.environ.get("CBBD_API_KEY")
    if not api_key:
        logging.warning("CBBD_API_KEY not found in environment. Skipping CBBD Stats integration.")
        return
        
    url = f"https://api.collegebasketballdata.com/stats/player/season?season={CURRENT_SEASON}"
    headers = {"Authorization": f"Bearer {api_key}"}
    
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    try:
        res = requests.get(url, headers=headers, timeout=15)
        res.raise_for_status()
        stats = res.json()
        
        logging.info(f"Fetched {len(stats)} season stat records from CBBD. Ingesting...")
        inserted_count = 0
        for i, p in enumerate(stats):
            name = p.get('name', '')
            team = p.get('team', '')
            if not name: continue
            
            # Since CBBD doesnt explicitly map ESPN IDs perfectly, we generate UUID off Name + Team
            athlete_uuid = str(uuid.uuid5(uuid.NAMESPACE_OID, name + team))
            
            ts_pct = p.get('trueShootingPct', 0.0)
            usg = p.get('usage', 0.0)
            per = p.get('PORPAG', 0.0)
            games_played = p.get('games', 1)
            ppg = round(p.get('points', 0) / games_played if games_played else 0, 1)
            
            cursor.execute('''
                INSERT OR IGNORE INTO Roster_Dim (athlete_uuid, canonical_name, school) 
                VALUES (?, ?, ?)
            ''', (athlete_uuid, name, team))
            
            cursor.execute(f'''
                INSERT INTO Fact_SeasonStats (athlete_uuid, season, true_shooting_pct, usage_rate, per, points_per_game, source)
                VALUES (?, {CURRENT_SEASON}, ?, ?, ?, ?, 'CBBD')
            ''', (athlete_uuid, ts_pct, usg, per, ppg))
            
            inserted_count += 1
            if inserted_count % 2500 == 0:
                logging.info(f"  ... inserted {inserted_count} athletes into the DB ...")
            
    except Exception as e:
        logging.error(f"Failed to fetch CBBD season stats: {e}")
        
    conn.commit()
    conn.close()

def ingest_wiki_metrics(athlete_wiki_title, db_path=DB_PATH):
    """Fetches Wikipedia pageviews"""
    end = datetime.now().strftime("%Y%m%d")
    start = (datetime.now() - timedelta(days=7)).strftime("%Y%m%d")
    url = f"https://wikimedia.org/api/rest_v1/metrics/pageviews/per-article/en.wikipedia/all-access/user/{athlete_wiki_title}/daily/{start}/{end}"
    headers = {"User-Agent": "MinerTrailblazers/1.0 (Contact: NIL_Engine_Group9@example.com)"}
    try:
        res = requests.get(url, headers=headers)
        if res.status_code == 200:
            data = res.json()
            return sum(item['views'] for item in data.get('items', []))
    except Exception as e:
        pass
    return 0

def ingest_gdelt_metrics(canonical_name, db_path=DB_PATH):
    """Fetches news volume from GDELT DOC 2.0 API"""
    safe_name = f'"{canonical_name}" AND "basketball"'
    url = f"https://api.gdeltproject.org/api/v2/doc/doc?query={safe_name}&mode=ToneCart&format=json"
    try:
        res = requests.get(url)
        if res.status_code == 200:
            tone_data = res.json().get('tonechart', [])
            return len(tone_data)
    except Exception as e:
        pass
    return 0

def ingest_sportsradar_ncaamb(db_path=DB_PATH):
    """Incorporates NCAAMB Team Standings Data via Sportsradar API."""
    api_key = os.environ.get("SPORTRADAR_API_KEY")
    if not api_key:
        logging.warning("SPORTRADAR_API_KEY not found. Skipping Sportsradar integration.")
        return

    access_level = os.environ.get("SPORTRADAR_ACCESS_LEVEL", "t") 
    url = f"https://api.sportradar.us/ncaamb/trial/v8/en/seasons/{CURRENT_SEASON}/REG/standings.json?api_key={{api_key}}"
    
    logging.info("Fetching Sportsradar NCAAMB Standings...")
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    try:
        res = requests.get(url)
        res.raise_for_status()
        data = res.json()
        
        # Traverse conferences -> teams -> records
        conferences = data.get('conferences', [])
        for conf in conferences:
            teams = conf.get('teams', [])
            for team in teams:
                # SportRadar provides standard names, we hash it to fit
                team_name = team.get('name', 'Unknown')
                team_uuid = str(uuid.uuid5(uuid.NAMESPACE_OID, team_name))
                wins = team.get('overall', {}).get('wins', 0)
                losses = team.get('overall', {}).get('losses', 0)
                win_pct = team.get('overall', {}).get('win_pct', 0.0)
                
                cursor.execute(f'''
                    INSERT OR REPLACE INTO Fact_TeamStandings (team_uuid, team_name, wins, losses, win_pct, season)
                    VALUES (?, ?, ?, ?, ?, {CURRENT_SEASON})
                ''', (team_uuid, team_name, wins, losses, win_pct))
                
        logging.info("Sportsradar team standings parsed and inserted.")
    except Exception as e:
        logging.error(f"Sportsradar fetch/parse failed: {e}")
        
    conn.commit()
    conn.close()

def ingest_attention_metrics(db_path=DB_PATH):
    """Automatically loops through Division 1 players to fetch Wikipedia and GDELT attention metrics."""
    logging.info("Starting batch extraction for Player Attention metrics...")
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    cursor.execute("SELECT athlete_uuid, canonical_name FROM Roster_Dim LIMIT 5")
    roster = cursor.fetchall()
    
    logging.info(f"Targeting {len(roster)} athletes for Wikipedia/GDELT queries (Limited to 5 for safety).")
    
    for uuid_val, name in roster:
        wiki_title = name.replace(" ", "_")
        views = ingest_wiki_metrics(wiki_title, db_path) or 0
        sentiment_vol = ingest_gdelt_metrics(name, db_path) or 0
        
        cursor.execute('''
            INSERT INTO Fact_PlayerAttention (athlete_uuid, daily_views, sentiment_score, recorded_date)
            VALUES (?, ?, ?, DATE('now'))
        ''', (uuid_val, views, sentiment_vol))
        
        time.sleep(1.5)
        
    conn.commit()
    conn.close()

def main():
    logging.basicConfig(level=logging.INFO)
    logging.info("Starting ELT process for CBBD-Integrated NIL Warehouse...")
    
    setup_warehouse()
    ingest_cbbd_season_stats() 
    ingest_static_nil()
    ingest_sportsradar_ncaamb()
    ingest_attention_metrics()
    
    # --- WAREHOUSE AUDIT ---
    logging.info("=========================================")
    logging.info("PIPELINE COMPLETE - WAREHOUSE AUDIT LOG")
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    for table in ['Roster_Dim', 'Fact_SeasonStats', 'Fact_TeamMarket', 'Fact_NILMarket', 'Fact_TeamStandings', 'Fact_PlayerAttention']:
        try:
            cursor.execute(f"SELECT COUNT(*) FROM {table}")
            count = cursor.fetchone()[0]
            logging.info(f"{table} Total Rows Inserted: {count}")
        except:
            pass
    conn.close()
    logging.info("=========================================")

if __name__ == "__main__":
    main()
