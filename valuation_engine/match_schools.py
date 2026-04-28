import sqlite3
import os
import difflib
import re

def clean_name(name):
    # Remove common prefixes/suffixes for better matching
    name = name.lower()
    name = re.sub(r'\b(university of|university at|the university of|college of|state university|state|university|college|st\.|st)\b', '', name)
    name = re.sub(r'[,.()\d]', '', name)
    # Remove at SUNY, etc.
    name = re.sub(r'\bsuny\b', '', name)
    return name.strip()

# 1. Load Scraped List (365 schools)
scraped_file = r"C:\Users\patey\.gemini\antigravity\brain\af7a5c7f-dcde-477c-832c-3360ca3c4c68\browser\scratchpad_jyt6ov3g.md"
scraped_data = []
with open(scraped_file, 'r', encoding='utf-8') as f:
    for line in f:
        if line.startswith(tuple(str(i) + '. ' for i in range(1, 368))):
            try:
                full_line = line.split('. ', 1)[1].strip()
                # Scraped list has format: "University of Alabama (Alabama, Bama)"
                main_name = full_line.split('(')[0].strip()
                nicks = []
                if '(' in full_line:
                    nicks_text = full_line.split('(')[1].split(')')[0]
                    nicks = [n.strip() for n in nicks_text.split(',')]
                scraped_data.append({'main': main_name, 'nicks': nicks})
            except:
                continue

# 2. Load DB Names (725 schools)
db_path = os.path.join(os.path.dirname(__file__), "..", "nil_warehouse.db")
conn = sqlite3.connect(db_path)
db_names = [r[0] for r in conn.execute("SELECT DISTINCT school FROM Roster_Dim").fetchall()]
conn.close()

# 3. Match
final_whitelist = []
unmatched = []

for entry in scraped_data:
    main = entry['main']
    nicks = entry['nicks']
    
    match_found = None
    
    # 1. Try exact/contained match on main name or nicks
    for db_name in db_names:
        if main.lower() == db_name.lower():
            match_found = db_name
            break
        for n in nicks:
            if n.lower() == db_name.lower():
                match_found = db_name
                break
    
    if match_found:
        final_whitelist.append(match_found)
        continue
        
    # 2. Try cleaned name containment
    c_main = clean_name(main)
    for db_name in db_names:
        c_db = clean_name(db_name)
        if c_main == c_db and len(c_main) > 2:
            match_found = db_name
            break
            
    if match_found:
        final_whitelist.append(match_found)
        continue

    # 3. Finally, try fuzzy match on cleaned names
    c_db_map = {clean_name(name): name for name in db_names if len(clean_name(name)) > 2}
    fuzzy_match = difflib.get_close_matches(c_main, list(c_db_map.keys()), n=1, cutoff=0.8)
    if fuzzy_match:
        final_whitelist.append(c_db_map[fuzzy_match[0]])
    else:
        unmatched.append(main)

final_whitelist = sorted(list(set(final_whitelist)))
print(f"Matched: {len(final_whitelist)}")
print(f"Unmatched: {len(unmatched)}")
if unmatched:
    print("\nSample Unmatched:", unmatched[:10])

with open("matched_d1_schools.txt", "w") as f:
    for name in final_whitelist:
        f.write(name + "\n")
