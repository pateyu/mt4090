import sqlite3
import os

db_path = os.path.join(os.path.dirname(__file__), "..", "nil_warehouse.db")
conn = sqlite3.connect(db_path)

print("--- TABLE LIST ---")
tables = conn.execute("SELECT name FROM sqlite_master WHERE type='table';").fetchall()
for t in tables:
    t_name = t[0]
    print(f"\nTable: {t_name}")
    cursor = conn.execute(f"PRAGMA table_info({t_name})")
    cols = [c[1] for c in cursor.fetchall()]
    print(f"Columns: {cols}")
    
    # Check for D1 indicators
    if t_name == "Roster_Dim":
        # Check first 5 schools
        schools = conn.execute("SELECT DISTINCT school FROM Roster_Dim LIMIT 10").fetchall()
        print(f"Sample Schools: {[s[0] for s in schools]}")

# Count unique schools in latest season
query_latest = """
SELECT count(DISTINCT r.school)
FROM Roster_Dim r
JOIN Fact_SeasonStats s ON r.athlete_uuid = s.athlete_uuid
WHERE s.season = (SELECT MAX(season) FROM Fact_SeasonStats)
"""
latest_schools = conn.execute(query_latest).fetchone()[0]
print(f"\nUnique Schools in Latest Season: {latest_schools}")

conn.close()
