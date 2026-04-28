from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import sys
import os

# Add local directory to path for imports
sys.path.append(os.path.dirname(__file__))

from swv_engine import calculate_swv
from dollar_estimator import estimate_nil_dollars
from portal_risk import calculate_portal_risk

app = FastAPI(title="Miner Trailblazers API")

# Allow CORS for the React Dashboard
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # In production, restrict to dashboard domain
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Cache the data so we only load and compute once on startup
# In a production environment this would be scheduled or triggered
_players_df = None

def get_players_data():
    global _players_df
    if _players_df is None:
        print("Calculating SWV Engine metrics...")
        df = calculate_swv()
        if len(df) == 0:
            raise HTTPException(status_code=500, detail="Database empty or unavailable")
            
        df = calculate_portal_risk(df)
        df = estimate_nil_dollars(df)
        
        # Sort by SWV descending by default
        df = df.sort_values(by='swv', ascending=False)
        _players_df = df
        
    return _players_df

def apply_custom_weights(df, w_porpag=30.0, w_usg=20.0, w_ts=15.0, w_ppp=15.0, w_win=10.0, w_wiki=10.0):
    total_w = float(w_porpag + w_usg + w_ts + w_ppp + w_win + w_wiki)
    if total_w <= 0:
        total_w = 1.0 # fallback
        
    df = df.copy()
    
    # Recalculate base SWV raw metrics dynamically
    df['swv_raw'] = (
        (w_porpag / total_w) * df['porpag_pct'] + 
        (w_usg / total_w) * df['usage_rate_pct'] + 
        (w_ts / total_w) * df['ts_pct_pct'] + 
        (w_ppp / total_w) * df['points_per_game_pct'] + 
        (w_win / total_w) * df['win_pct_pct'] + 
        (w_wiki / total_w) * df['wiki_views_pct']
    )
    
    # Rescale to 0-99
    min_swv = df['swv_raw'].min()
    max_swv = df['swv_raw'].max()
    df['swv'] = ((df['swv_raw'] - min_swv) / (max_swv - min_swv)) * 99.0
    df['swv'] = df['swv'].round(1)
    
    # Re-evaluate NIL dollar maps based strictly on the newly calibrated metric
    df = estimate_nil_dollars(df)
    
    # Sort
    return df.sort_values(by='swv', ascending=False)


@app.get("/api/dashboard/kpi")
def get_dashboard_kpi(w_porpag: float = 30.0, w_usg: float = 20.0, w_ts: float = 15.0, w_ppp: float = 15.0, w_win: float = 10.0, w_wiki: float = 10.0):
    """Returns top-level metrics for the dashboard home page."""
    df = get_players_data()
    # Apply dynamic UI weights
    df = apply_custom_weights(df, w_porpag, w_usg, w_ts, w_ppp, w_win, w_wiki)
    
    # KPIs as seen on the dashboard mockup
    total_tracked = len(df)
    
    # High Portal Risk count (>70% risk)
    high_risk_count = len(df[df['portal_risk_pct'] > 70])
    
    total_nil_market = df['nil_valuation'].sum() if 'nil_valuation' in df.columns else 0
    avg_swv = df['swv'].mean() if 'swv' in df.columns else 0
    
    return {
        "tracked_targets": total_tracked,
        "high_portal_risk": high_risk_count,
        "total_nil_market": total_nil_market,
        "avg_swv": round(avg_swv, 1)
    }

@app.get("/api/players")
def get_players(limit: int = 5000, search: str = None, w_porpag: float = 30.0, w_usg: float = 20.0, w_ts: float = 15.0, w_ppp: float = 15.0, w_win: float = 10.0, w_wiki: float = 10.0):
    """Returns the master list of players ranked by SWV."""
    df = get_players_data()
    # Apply dynamic UI weights
    df = apply_custom_weights(df, w_porpag, w_usg, w_ts, w_ppp, w_win, w_wiki)

    if search:
        df = df[df['name'].str.contains(search, case=False, na=False)]
    
    # Take top N
    top_df = df.head(limit)
    
    # Format for JSON
    players = []
    for _, row in top_df.iterrows():
        # Scale TS% appropriately if needed (usually 0-1)
        ts_pct_val = row['ts_pct'] * 100 if row['ts_pct'] <= 1.0 else row['ts_pct']
        
        players.append({
            "id": row['athlete_uuid'],
            "name": row['name'],
            "team": row['school'],
            "swv": row['swv'],
            "o_swv": row['o_swv'],
            "d_swv": row['d_swv'],
            "nil_cap": row['nil_formatted'],
            "ts_pct": round(ts_pct_val, 1),
            "usage_rate": round(row['usage_rate'], 1),
            "points_per_game": round(row['points_per_game'], 1),
            "ppp": row['ppp'],
            "portal_risk": row['portal_risk_pct']
        })
        
    return {"players": players}

@app.get("/api/players/{player_id}")
def get_player(player_id: str):
    """Returns detailed metrics for a single player."""
    df = get_players_data()
    player_row = df[df['athlete_uuid'] == player_id]
    
    if len(player_row) == 0:
        raise HTTPException(status_code=404, detail="Player not found")
        
    row = player_row.iloc[0]
    
    ts_pct_val = row['ts_pct'] * 100 if row['ts_pct'] <= 1.0 else row['ts_pct']
    
    return {
        "id": row['athlete_uuid'],
        "name": row['name'],
        "team": row['school'],
        "swv": row['swv'],
        "o_swv": row['o_swv'],
        "d_swv": row['d_swv'],
        "nil_cap": row['nil_formatted'],
        "nil_raw": row['nil_valuation'],
        "ts_pct": round(ts_pct_val, 1),
        "usage_rate": round(row['usage_rate'], 1),
        "ppp": row['ppp'],
        "porpag": row['porpag'],
        "points_per_game": row['points_per_game'],
        "portal_risk": row['portal_risk_pct']
    }

if __name__ == "__main__":
    import uvicorn
    # Start the server
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)
