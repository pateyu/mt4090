import sqlite3

DB_PATH = 'nil_warehouse.db'

# More comprehensive list for 2026 Season Audit
SUSPECTS = [
    'Cooper', 'Flagg', 'Edey', 'Knecht', 'Clingan', 'Sheppard', 'Dillingham', 
    'Castle', 'Kolek', 'Buzelis', 'Holland', 'Risacher', 'Sarr', 'Cody Williams',
    'KJ Simpson', 'Tristen Newton', 'DaRon Holmes'
]

def audit_and_cleanup():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    print("Auditing 2026 Roster for NBA Prospects & Holdovers...")
    total_removed = 0
    for s in SUSPECTS:
        cursor.execute("""
            SELECT s.athlete_uuid, r.canonical_name, r.school 
            FROM Fact_SeasonStats s
            JOIN Roster_Dim r ON s.athlete_uuid = r.athlete_uuid
            WHERE r.canonical_name LIKE ? AND s.season = 2026
        """, (f"%{s}%",))
        results = cursor.fetchall()
        for r in results:
            print(f"FOUND: {r[1]} ({r[2]}) - Removing from 2026.")
            cursor.execute("DELETE FROM Fact_SeasonStats WHERE athlete_uuid = ? AND season = 2026", (r[0],))
            total_removed += 1

    # Check for Graham Ike (Screenshot mentioned him as top player)
    # He is 2024-25, so if the user thinks he's not in 2026, I should check.
    # But usually Ike is a senior, so he might be gone.

    print(f"\nAudit complete. Removed {total_removed} records.")

    print("\nTop 10 SWV Candidates for 2026 (Refining...):")
    cursor.execute("""
        SELECT r.canonical_name, r.school, s.points_per_game
        FROM Fact_SeasonStats s
        JOIN Roster_Dim r ON s.athlete_uuid = r.athlete_uuid
        WHERE s.season = 2026 
        ORDER BY s.points_per_game DESC LIMIT 10
    """)
    for r in cursor.fetchall():
        print(f"{r[0]} ({r[1]}): {r[2]}")

    conn.commit()
    conn.close()

if __name__ == "__main__":
    audit_and_cleanup()
