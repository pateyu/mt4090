import sqlite3

conn = sqlite3.connect('nil_warehouse.db')
c = conn.cursor()

# Check Cameron Boozer's stats specifically
print("Cameron Boozer Stats Audit:")
c.execute("SELECT r.canonical_name, s.true_shooting_pct, s.usage_rate, s.points_per_game, s.per FROM Fact_SeasonStats s JOIN Roster_Dim r ON s.athlete_uuid = r.athlete_uuid WHERE r.canonical_name LIKE '%Boozer%' AND s.season = 2026")
for row in c.fetchall():
    print(row)

# Check distribution of TS% and USG% to see if scales are inconsistent
print("\nTS% and USG% Range Audit (2026):")
c.execute("SELECT AVG(true_shooting_pct), MAX(true_shooting_pct), AVG(usage_rate), MAX(usage_rate) FROM Fact_SeasonStats WHERE season = 2026")
print(c.fetchone())

conn.close()
