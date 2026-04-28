import sqlite3
import os

# Align with swv_engine.py path logic
db_path = os.path.join(os.path.dirname(__file__), "..", "nil_warehouse.db")
conn = sqlite3.connect(db_path)

# Count WITH WHITELIST (current engine logic)
D1_WHITELIST = {
    'Alabama', 'Arizona', 'Arizona State', 'Arkansas', 'Auburn', 'Baylor', 'Boston College', 'BYU', 'California', 
    'Cincinnati', 'Clemson', 'Colorado', 'Duke', 'Florida', 'Florida State', 'Georgia', 'Georgia Tech', 'Houston', 
    'Illinois', 'Indiana', 'Iowa', 'Iowa State', 'Kansas', 'Kansas State', 'Kentucky', 'LSU', 'Louisville', 
    'Maryland', 'Miami', 'Michigan', 'Michigan State', 'Minnesota', 'Mississippi State', 'Missouri', 'NC State', 
    'Nebraska', 'North Carolina', 'Northwestern', 'Notre Dame', 'Ohio State', 'Oklahoma', 'Oklahoma State', 'Ole Miss', 
    'Oregon', 'Oregon State', 'Penn State', 'Pittsburgh', 'Purdue', 'Rutgers', 'South Carolina', 'Stanford', 'Syracuse', 
    'TCU', 'Tennessee', 'Texas', 'Texas A&M', 'Texas Tech', 'UCLA', 'USC', 'Utah', 'Vanderbilt', 'Virginia', 
    'Virginia Tech', 'Wake Forest', 'Washington', 'Washington State', 'West Virginia', 'Wisconsin',
    'Gonzaga', 'San Diego State', 'Boise State', 'UNLV', 'Utah State', 'Saint Mary\'s', 'Memphis', 'Florida Atlantic', 
    'New Mexico', 'Colorado State', 'Drake', 'Dayton', 'VCU', 'St. John\'s', 'Villanova', 'Creighton', 
    'Marquette', 'UConn', 'Xavier', 'Seton Hall', 'Providence', 'Butler', 'Grand Canyon', 'Princeton', 'Yale'
}

query_whitelist = f"SELECT count(*) FROM Roster_Dim r JOIN Fact_SeasonStats s ON r.athlete_uuid = s.athlete_uuid WHERE s.season = 2026 AND r.school IN ({','.join(['?' for _ in D1_WHITELIST])});"
count_w = conn.execute(query_whitelist, list(D1_WHITELIST)).fetchone()[0]

# Count TOTAL in DB (potential expansion)
query_total = "SELECT count(*) FROM Fact_SeasonStats WHERE season = 2026 AND usage_rate > 5.0 AND points_per_game > 1.0;"
count_total = conn.execute(query_total).fetchone()[0]

# Count unique schools
query_schools = "SELECT count(DISTINCT team_name) FROM Fact_TeamStandings WHERE season = 2026;"
count_schools = conn.execute(query_schools).fetchone()[0]

print(f"Current Dashboard Prospects (Whitelist): {count_w}")
print(f"Total D1 Rosters Available (No Whitelist): {count_total}")
print(f"Total D1 Programs tracked: {count_schools}")

conn.close()
