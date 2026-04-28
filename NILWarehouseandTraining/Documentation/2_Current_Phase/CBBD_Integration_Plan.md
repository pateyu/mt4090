# CBBD Integration Strategy
**Author:** AI Assistant
**Date:** Current Phase

## Overview
CBBD (CollegeBasketballData.com) is an excellent resource that fundamentally solves the biggest weakness of our current ESPN pipeline.

## Why CBBD Makes Sense
Right now, our pipeline queries the ESPN **Daily Scoreboard**. This means if you run the script today, it only captures the points, rebounds, and assists from the games played **today**. To get a player's season-long statistics, you would have to leave a CRON job running every single night for 6 months.

By implementing the CBBD API, we can send a single API request for `/players/seasonStats?year=2024` and instantly pull **Season-Long Averages** for every single player in Division 1 basketball. This completely bypasses the ESPN daily limitation!

## Impact on 1,000 Request Limit
The 1,000 free request limit is incredibly generous because CBBD allows bulk querying.
- By calling `player/seasonStats (year=2024)`, we download the entire demographic in *one single request* out of our 1,000 limit. 
- We can easily pull advanced metrics (True Shooting Percentage, PER, Usage Rate) across all D1 teams while consuming less than 10 requests maximum.

## Proposed Changes
1. **Remove:** The daily `ingest_todays_games()` ESPN scoreboard parser logic. It is no longer necessary.
2. **Add:** A new `ingest_cbbd_season_stats()` function that queries the CBBD API (`https://api.collegebasketballdata.com/players/seasonStats?year=2024`).
3. **Modify SQLite Schema:** Alter the `Fact_GameStats` table to `Fact_SeasonStats` to hold advanced season-long aggregations (True Shooting Percentage, Usage Rate, PER) rather than single-game snapshots.
