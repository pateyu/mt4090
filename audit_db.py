import sqlite3
import os

DB_PATH = 'NILWarehouseandTraining/Code/nil_warehouse.db'

def audit():
    if not os.path.exists(DB_PATH):
        print(f"Error: {DB_PATH} not found.")
        return
    
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    max_season = cursor.execute("SELECT MAX(season) FROM Fact_SeasonStats").fetchone()[0]
    count_2026 = cursor.execute("SELECT COUNT(*) FROM Fact_SeasonStats WHERE season = 2026").fetchone()[0]
    count_overall = cursor.execute("SELECT COUNT(*) FROM Fact_SeasonStats").fetchone()[0]
    
    print(f"Max Season: {max_season}")
    print(f"2026 Season Row Count: {count_2026}")
    print(f"Total Rows in Fact_SeasonStats: {count_overall}")
    
    conn.close()

if __name__ == "__main__":
    audit()
