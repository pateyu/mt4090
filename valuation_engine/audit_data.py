import sqlite3
import os

db_path = os.path.join(os.path.dirname(__file__), "..", "nil_warehouse.db")
conn = sqlite3.connect(db_path)

# Check Roster_Dim sample
print("--- Roster_Dim Sample ---")
cursor = conn.execute("SELECT * FROM Roster_Dim LIMIT 1")
cols = [description[0] for description in cursor.description]
print(cols)
print(cursor.fetchone())

# Check Fact_SeasonStats sample
print("\n--- Fact_SeasonStats Sample ---")
cursor = conn.execute("SELECT * FROM Fact_SeasonStats LIMIT 1")
cols = [description[0] for description in cursor.description]
print(cols)
print(cursor.fetchone())

# Check unique schools and conferences
print("\n--- Unique Schools/Conferences (First 20) ---")
try:
    results = conn.execute("SELECT DISTINCT school FROM Roster_Dim LIMIT 20").fetchall()
    print("Schools:", [r[0] for r in results])
except:
    pass

conn.close()
