import requests
import json
from bs4 import BeautifulSoup
import csv
import logging

def fetch_on3_data():
    url = 'https://www.on3.com/nil/rankings/player/college/basketball/'
    # Using standard header to bypass simple browser verifications
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
    }
    
    logging.info(f"Targeting active On3 Ranking Infrastructure: {url}")
    try:
        response = requests.get(url, headers=headers)
        response.raise_for_status()
    except Exception as e:
        logging.error(f"Failed to connect to On3: {e}")
        return []

    soup = BeautifulSoup(response.text, 'html.parser')
    script_tag = soup.find('script', id='__NEXT_DATA__')
    
    if not script_tag:
        logging.error("CRITICAL: Could not locate `__NEXT_DATA__` JSON block. DOM architecture may have shifted.")
        return []

    logging.info("Successfully intercepted NEXT_DATA backend payload. Locating player matrix...")
    data = json.loads(script_tag.string)
    
    # Recursively dig through the nested JSON dicts until we hit the actual athlete array
    def find_players(obj):
        if isinstance(obj, dict):
            if 'list' in obj and isinstance(obj['list'], list) and len(obj['list']) > 0 and 'person' in obj['list'][0]:
                return obj['list']
            for k, v in obj.items():
                res = find_players(v)
                if res: return res
        elif isinstance(obj, list):
            for item in obj:
                res = find_players(item)
                if res: return res
        return None

    players = find_players(data)
    return players if players else []

def parse_and_export(players):
    output_file = 'on3_market_deals.csv'
    logging.info(f"Extracting discrete vectors for {len(players)} athletes...")
    
    records = []
    for p in players:
        person = p.get('person', {})
        name = person.get('name', 'Unknown Prospect')
        
        # Rating Interpolation
        rating_data = person.get('rating') or {}
        rating = rating_data.get('consensusRating') or rating_data.get('rating') or 0.0
        
        # School / Status Merging
        status = person.get('status') or {}
        if status.get('isCommitted') or status.get('isSigned'):
            school = status.get('committedOrganizationSlug', 'Unknown').replace('-', ' ').title()
        else:
            school = 'Free Agent / Unknown'
        
        # NIL Valuation 
        val_data = p.get('valuation') or {}
        valuation = val_data.get('valuation')
        if not valuation:
            valuation = 'LOCKED'
            
        # Social Followings
        followers = val_data.get('followers', 0)
        
        records.append({
            'Name': name,
            'School': school,
            'Rating': round(rating, 2) if rating else '',
            'NIL_Valuation': valuation,
            'Total_Followers': followers
        })
        
    logging.info(f"Writing {len(records)} structured rosters to -> {output_file}...")
    with open(output_file, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=['Name', 'School', 'Rating', 'NIL_Valuation', 'Total_Followers'])
        writer.writeheader()
        writer.writerows(records)
        
    logging.info("Extraction Complete! Check root directory for CSV compilation.")

if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    players = fetch_on3_data()
    if players:
        parse_and_export(players)
    else:
        logging.error("Pipeline ran dry. Array failed to securely aggregate.")
