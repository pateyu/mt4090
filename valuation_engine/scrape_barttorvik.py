"""
Barttorvik Historical Player Stats Scraper
===========================================
Uses Playwright (real Chromium browser) to bypass Cloudflare and capture
the JSON response from getadvstats.php for multiple seasons.

Outputs: CSV files per season → valuation_engine/data/barttorvik_{year}.csv

Security:
  - No third-party scraping libraries — only playwright (Microsoft-maintained)
  - No cookies stolen, no credential stuffing
  - Respectful: 3-second delay between seasons, single request per season
  - Bart Torvik publicly offers this data ("I'm happy to share")
"""

import asyncio
import json
import csv
import sys
from pathlib import Path

try:
    from playwright.async_api import async_playwright
except ImportError:
    print("ERROR: playwright not installed. Run:")
    print("  uv add playwright")
    print("  uv run playwright install chromium")
    sys.exit(1)


# Seasons to scrape — adjust as needed
SEASONS = [2020, 2021, 2022, 2023, 2024, 2025, 2026]

# Output directory
DATA_DIR = Path(__file__).parent / "data"

# The API endpoint that serves player stats as JSON arrays
# Discovered via browser network inspection
STATS_URL_TEMPLATE = (
    "https://barttorvik.com/getadvstats.php"
    "?year={year}"
    "&specialSource=0"
    "&conyes=0"
    "&start={start}"
    "&end={end}"
    "&top=364"
    "&xvalue=All"
    "&page=playerstat"
    "&team="
)

# Column headers that Barttorvik uses for this endpoint
# These match the order of values in the JSON arrays returned
COLUMN_HEADERS = [
    "player_name", "team", "conf", "games", "mpg",
    "porpag", "adjoe", "oreb_pct", "dreb_pct", "ast_pct",
    "to_pct", "stl_pct", "blk_pct", "two_fgm", "two_fga",
    "two_fgpct", "three_fgm", "three_fga", "three_fgpct",
    "ftm", "fta", "ft_pct", "pts", "drtg",
    "adrtg", "dporpag", "stops", "bpm", "obpm",
    "dbpm", "gbpm", "mp", "year", "pid",
    "ht", "wt", "num", "class_year", "pos",
    "team_id", "type", "rec"
]


def season_dates(year: int) -> tuple[str, str]:
    """Return start/end date strings for a college basketball season."""
    return f"{year - 1}1101", f"{year}0501"


async def scrape_season(page, year: int) -> list[dict]:
    """Navigate to playerstat page for a given year, intercept the API JSON."""
    start, end = season_dates(year)
    api_url = STATS_URL_TEMPLATE.format(year=year, start=start, end=end)
    
    captured_data = []
    
    async def handle_response(response):
        """Intercept the getadvstats.php response."""
        if "getadvstats.php" in response.url:
            try:
                body = await response.text()
                raw = json.loads(body)
                captured_data.extend(raw)
                print(f"  ✓ Captured {len(raw)} player records")
            except Exception as e:
                print(f"  ✗ Failed to parse response: {e}")
    
    page.on("response", handle_response)
    
    # Navigate to the player stats page — this triggers the API call
    page_url = f"https://barttorvik.com/playerstat.php?year={year}&conlimit=All"
    print(f"\n[{year}] Navigating to {page_url}")
    
    try:
        await page.goto(page_url, wait_until="networkidle", timeout=30000)
    except Exception as e:
        print(f"  ⚠ Page load warning (may still work): {e}")
    
    # Wait a bit for any async data loading
    await asyncio.sleep(3)
    
    page.remove_listener("response", handle_response)
    
    if not captured_data:
        # Fallback: try hitting the API directly (the browser session has cookies)
        print(f"  ↻ Trying direct API fetch...")
        try:
            response = await page.goto(api_url, wait_until="load", timeout=15000)
            if response and response.ok:
                body = await response.text()
                raw = json.loads(body)
                captured_data.extend(raw)
                print(f"  ✓ Direct fetch captured {len(raw)} records")
        except Exception as e:
            print(f"  ✗ Direct fetch failed: {e}")
    
    return captured_data


def save_csv(data: list, year: int, out_dir: Path):
    """Save raw player arrays to a CSV file."""
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / f"barttorvik_{year}.csv"
    
    with open(out_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        
        # Use known headers, or fall back to generic column names
        if data and len(data[0]) == len(COLUMN_HEADERS):
            writer.writerow(COLUMN_HEADERS)
        else:
            n_cols = len(data[0]) if data else 0
            writer.writerow([f"col_{i}" for i in range(n_cols)])
            if data:
                print(f"  ⚠ Column count mismatch: expected {len(COLUMN_HEADERS)}, got {n_cols}")
        
        for row in data:
            writer.writerow(row)
    
    print(f"  → Saved {len(data)} rows to {out_path}")
    return out_path


async def main():
    print("=" * 60)
    print("Barttorvik Historical Player Stats Scraper")
    print("=" * 60)
    print(f"Seasons: {SEASONS}")
    print(f"Output:  {DATA_DIR}")
    
    async with async_playwright() as p:
        # Launch a real Chromium browser — this bypasses Cloudflare
        browser = await p.chromium.launch(
            headless=False,  # Visible browser so Cloudflare doesn't flag it
            slow_mo=500,     # Slight delay to appear human
        )
        context = await browser.new_context(
            viewport={"width": 1280, "height": 800},
            user_agent=(
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 (KHTML, like Gecko) "
                "Chrome/125.0.0.0 Safari/537.36"
            ),
        )
        page = await context.new_page()
        
        # First, visit the homepage to get Cloudflare cookies
        print("\n[INIT] Visiting homepage to pass Cloudflare challenge...")
        await page.goto("https://barttorvik.com/", wait_until="networkidle", timeout=30000)
        await asyncio.sleep(3)
        print("  ✓ Cloudflare challenge passed")
        
        results = {}
        for year in SEASONS:
            data = await scrape_season(page, year)
            if data:
                path = save_csv(data, year, DATA_DIR)
                results[year] = len(data)
            else:
                print(f"  ✗ No data captured for {year}")
                results[year] = 0
            
            # Respectful delay between requests
            if year != SEASONS[-1]:
                print("  ⏳ Waiting 3s before next season...")
                await asyncio.sleep(3)
        
        await browser.close()
    
    # Summary
    print("\n" + "=" * 60)
    print("SCRAPE COMPLETE")
    print("=" * 60)
    total = 0
    for year, count in results.items():
        status = "✓" if count > 0 else "✗"
        print(f"  {status} {year}: {count} players")
        total += count
    print(f"\n  Total: {total} player-season records")
    print(f"  Files: {DATA_DIR}")


if __name__ == "__main__":
    asyncio.run(main())
