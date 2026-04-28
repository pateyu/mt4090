import sqlite3
import pandas as pd
import os

DB_PATH = os.path.join(os.path.dirname(__file__), "..", "nil_warehouse.db")

def calculate_swv(db_path=DB_PATH):
    """Calculates the 0-99 Miner Trailblazers Value (MTV) for all Division 1 MBB players."""
    conn = sqlite3.connect(db_path)
    
    D1_WHITELIST = {
        'Abilene Christian', 'Air Force', 'Akron', 'Alabama', 'Alabama A&M', 'Alabama State', 'Alcorn State', 
        'American', 'Appalachian State', 'Arizona', 'Arizona State', 'Arkansas', 'Arkansas State', 'Arkansas-Pine Bluff', 
        'Army West Point', 'Auburn', 'Austin Peay', 'BYU', 'Ball State', 'Baylor', 'Bellarmine', 'Belmont', 
        'Bethune-Cookman', 'Binghamton', 'Boise State', 'Boston College', 'Boston University', 'Bowling Green', 
        'Bradley', 'Brown', 'Bryant', 'Bucknell', 'Butler', 'Cal Poly', 'Cal State Bakersfield', 'Cal State Fullerton', 
        'Cal State Northridge', 'California', 'California Baptist', 'Campbell', 'Canisius', 'Central Arkansas', 
        'Central Connecticut', 'Central Michigan', 'Charleston', 'Charleston Southern', 'Charlotte', 'Chattanooga', 
        'Chicago State', 'Cincinnati', 'Clemson', 'Cleveland State', 'Coastal Carolina', 'Colgate', 'Colorado', 
        'Colorado State', 'Columbia', 'Coppin State', 'Cornell', 'Creighton', 'Dartmouth', 'Davidson', 'Dayton', 
        'DePaul', 'Delaware', 'Delaware State', 'Denver', 'Detroit Mercy', 'Drake', 'Drexel', 'Duke', 'Duquesne', 
        'East Carolina', 'East Tennessee State', 'Eastern Illinois', 'Eastern Kentucky', 'Eastern Michigan', 
        'Eastern Washington', 'Elon', 'Evansville', 'FAU', 'FGCU', 'FIU', 'Fairfield', 'Fairleigh Dickinson', 
        'Florida', 'Florida A&M', 'Florida State', 'Fordham', 'Fresno State', 'Furman', 'GW', 'Gardner-Webb', 
        'George Mason', 'Georgetown', 'Georgia', 'Georgia Southern', 'Georgia State', 'Georgia Tech', 'Gonzaga', 
        'Grand Canyon', 'Green Bay', 'Hampton', 'Harvard', 'Hawaii', 'High Point', 'Hofstra', 'Holy Cross', 
        'Houston', 'Houston Christian', 'Howard', 'IU Indy', 'IU Indianapolis', 'Iona', 'Iowa', 'Iowa State', 
        'Jackson State', 'Jacksonville', 'Jacksonville State', 'James Madison', 'Kansas', 'Kansas State', 
        'Kennesaw State', 'Kent State', 'Kentucky', 'LSU', 'La Salle', 'Lafayette', 'Lamar', 'Le Moyne', 'Lehigh', 
        'Liberty', 'Lipscomb', 'Little Rock', 'Long Beach State', 'Longwood', 'Louisiana', 'Louisiana Tech', 
        'Louisville', 'Loyola Chicago', 'Loyola Maryland', 'Loyola Marymount', 'Maine', 'Manhattan', 'Marist', 
        'Marquette', 'Marshall', 'Maryland', 'Maryland Eastern Shore', 'McNeese', 'Memphis', 'Mercer', 'Merrimack', 
        'Miami', 'Miami (OH)', 'Michigan', 'Michigan State', 'Middle Tennessee', 'Milwaukee', 'Minnesota', 
        'Mississippi State', 'Mississippi Valley State', 'Missouri', 'Missouri State', 'Monmouth', 'Montana', 
        'Montana State', 'Morgan State', 'Mount St. Mary\'s', 'Murray State', 'NC State', 'NJIT', 'Navy', 'Nebraska', 
        'Nevada', 'New Hampshire', 'New Mexico', 'New Mexico State', 'New Orleans', 'Niagara', 'Nicholls', 
        'Norfolk State', 'North Alabama', 'North Carolina', 'North Carolina A&T', 'North Carolina Central', 
        'North Dakota', 'North Dakota State', 'North Florida', 'North Texas', 'Northeastern', 'Northern Arizona', 
        'Northern Colorado', 'Northern Illinois', 'Northern Iowa', 'Northern Kentucky', 'Northwestern', 
        'Northwestern State', 'Notre Dame', 'Oakland', 'Ohio', 'Ohio State', 'Oklahoma', 'Oklahoma State', 'Old Dominion', 
        'Ole Miss', 'Omaha', 'Oral Roberts', 'Oregon', 'Oregon State', 'Pacific', 'Penn', 'Penn State', 'Pepperdine', 
        'Pittsburgh', 'Portland', 'Portland State', 'Prairie View A&M', 'Presbyterian', 'Princeton', 'Providence', 
        'Purdue', 'Purdue Fort Wayne', 'Queens', 'Quinnipiac', 'Radford', 'Rhode Island', 'Rice', 'Richmond', 'Rider', 
        'Robert Morris', 'Rutgers', 'SEC', 'SIU Edwardsville', 'SMU', 'Sacramento State', 'Sacred Heart', 'Saint Francis', 
        'Saint Francis (PA)', 'Saint Joseph\'s', 'Saint Louis', 'Saint Mary\'s', 'Saint Peter\'s', 'Sam Houston', 
        'Samford', 'San Diego', 'San Diego State', 'San Francisco', 'San Jose State', 'Santa Clara', 'Seattle', 
        'Seton Hall', 'Siena', 'South Alabama', 'South Carolina', 'South Carolina Upstate', 'South Dakota', 
        'South Dakota State', 'South Florida', 'Southeast Missouri State', 'Southern', 'Southern Illinois', 
        'Southern Indiana', 'Southern Miss', 'Southern Utah', 'St. Bonaventure', 'St. John\'s', 'St. Thomas (TX)', 
        'Stanford', 'Stephen F. Austin', 'Stetson', 'Stonehill', 'Stony Brook', 'Syracuse', 'TCU', 'Tarleton State', 
        'Temple', 'Tennessee', 'Tennessee State', 'Tennessee Tech', 'Texas', 'Texas A&M', 'Texas A&M-Corpus Christi', 
        'Texas Southern', 'Texas State', 'Texas Tech', 'The Citadel', 'Toledo', 'Towson', 'Troy', 'Tulane', 'Tulsa', 
        'UAB', 'UAlbany', 'UC Davis', 'UC Irvine', 'UC Riverside', 'UC San Diego', 'UC Santa Barbara', 'UCF', 'UCLA', 
        'UConn', 'UIC', 'UMBC', 'UMass', 'UMass Lowell', 'UNC Asheville', 'UNC Greensboro', 'UNC Wilmington', 'UNCW', 
        'UNLV', 'USC', 'USC Upstate', 'UT Arlington', 'UT Martin', 'UT Rio Grande Valley', 'UTEP', 'UTSA', 'Utah State', 
        'Utah Tech', 'Utah Valley', 'VCU', 'VMI', 'Valparaiso', 'Vanderbilt', 'Vermont', 'Villanova', 'Virginia', 
        'Virginia Tech', 'Wagner', 'Wake Forest', 'Washington', 'Washington State', 'Weber State', 'West Georgia', 
        'West Virginia', 'Western Carolina', 'Western Illinois', 'Western Kentucky', 'Western Michigan', 'Wichita State', 
        'William & Mary', 'Winthrop', 'Wisconsin', 'Wofford', 'Wright State', 'Wyoming', 'Xavier', 'Yale', 
        'Youngstown State'
    }
    
    # 1. Fetch base stats for the current season - Filtered for D1 Men's
    query = f'''
        SELECT 
            r.athlete_uuid,
            r.canonical_name as name,
            r.school,
            s.points_per_game,
            s.true_shooting_pct as ts_pct,
            s.usage_rate,
            s.per as porpag,
            t.win_pct,
            COALESCE(a.daily_views, 0) as wiki_views
        FROM Roster_Dim r
        JOIN Fact_SeasonStats s ON r.athlete_uuid = s.athlete_uuid
        LEFT JOIN Fact_TeamStandings t ON r.school = t.team_name AND s.season = t.season
        LEFT JOIN Fact_PlayerAttention a ON r.athlete_uuid = a.athlete_uuid
        WHERE s.season = (SELECT MAX(season) FROM Fact_SeasonStats)
        AND s.usage_rate > 5.0
        AND s.points_per_game > 1.0
        AND r.school IN ({','.join(['?' for _ in D1_WHITELIST])})
    '''
    df = pd.read_sql_query(query, conn, params=list(D1_WHITELIST))
    
    # Fill NAs
    df.fillna({'win_pct': 0.5, 'wiki_views': 0, 'points_per_game': 0, 
               'ts_pct': 0, 'usage_rate': 0, 'porpag': 0}, inplace=True)
               
    if len(df) == 0:
        return pd.DataFrame()
        
    # 2. Calculate Percentiles (0 to 100)
    # Use vectorized .rank(pct=True) to compute percentiles instantly (O(N log N)) instead of O(N^2) apply
    df['porpag_pct'] = df['porpag'].rank(pct=True) * 100
    df['usage_rate_pct'] = df['usage_rate'].rank(pct=True) * 100
    df['ts_pct_pct'] = df['ts_pct'].rank(pct=True) * 100
    df['points_per_game_pct'] = df['points_per_game'].rank(pct=True) * 100
    df['win_pct_pct'] = df['win_pct'].rank(pct=True) * 100
    df['wiki_views_pct'] = df['wiki_views'].rank(pct=True) * 100
        
    # 3. Apply SWV Formula Weights
    # 30% PORPAG, 20% Usage, 15% TS%, 15% PPG, 10% WinPct, 10% WikiViews
    df['swv_raw'] = (
        0.30 * df['porpag_pct'] + 
        0.20 * df['usage_rate_pct'] + 
        0.15 * df['ts_pct_pct'] + 
        0.15 * df['points_per_game_pct'] + 
        0.10 * df['win_pct_pct'] + 
        0.10 * df['wiki_views_pct']
    )
    
    # Scale exactly to 0-99
    min_swv = df['swv_raw'].min()
    max_swv = df['swv_raw'].max()
    df['swv'] = ((df['swv_raw'] - min_swv) / (max_swv - min_swv)) * 99.0
    
    # Round to 1 decimal
    df['swv'] = df['swv'].round(0)
    
    # Calculate O-SWV (Offensive) and D-SWV (Defensive stub)
    df['o_swv'] = ((0.5 * df['porpag_pct'] + 0.5 * df['ts_pct_pct']) / 100) * 99.0
    df['d_swv'] = df['swv'] * 0.85 # Stub
    
    df['o_swv'] = df['o_swv'].round(0)
    df['d_swv'] = df['d_swv'].round(0)
    
    # Provide a 'ppp' (Points Per Possession proxy) for the dashboard
    df['ppp'] = (df['ts_pct'] * 2).round(2)
    
    conn.close()
    
    # Return the clean dataframe formatted for the dashboard and downstream
    return df[['athlete_uuid', 'name', 'school', 'swv', 'o_swv', 'd_swv', 
               'ts_pct', 'ppp', 'points_per_game', 'porpag', 'win_pct', 'usage_rate',
               'porpag_pct', 'usage_rate_pct', 'ts_pct_pct', 'points_per_game_pct', 
               'win_pct_pct', 'wiki_views_pct']]

if __name__ == "__main__":
    # Test run
    results = calculate_swv()
    print(f"Calculated SWV for {len(results)} players.")
    print(results.sort_values(by='swv', ascending=False).head(10))
