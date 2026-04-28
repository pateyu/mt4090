# Miner Trailblazers Project Architecture & File Dictionary

This directory maps out the core scripts, scrapers, and Machine Learning models designed for the **Miner Trailblazers NIL Valuation Engine**. The repository natively bridges massive College Basketball advanced analytics with real-world USD targets to simulate the financial landscape of active NCAA athletes.

---

## 1. Web Scrapers & Ingestion Pipelines
These scripts are responsible for aggregating pure, real-world data and storing it into the `nil_warehouse.db`.

* **`on3_scraper.py`**: A native Next.js stealth scraper. It mathematically bypasses On3's React rendering and intercepts their `__NEXT_DATA__` JSON block to natively download the USD valuations for the Top 100 players in absolute secrecy.
* **`ingestion_pipeline_CBBD.py`**: The modernized API puller that loops through `CollegeBasketballData` (CBBD) to extract the primary advanced analytics metrics (`PORPAG`, `True_Shooting_Pct`, `Usage_Rate`).
* **`ingestion_pipeline_ESPN.py`** & **`ingestion_pipeline_CBBD_ESPN.py`**: Earlier, hybrid scraping methods utilizing ESPN box-scores before the codebase transitioned primarily to the richer CBBD metric framework.

## 2. Machine Learning Predictive Architecture
These files handle parsing the raw datasets and constructing XGBoost Regressors to generate predictions.

* **`train_on3_model.py`**: A hyper-focused script that trains uniquely on the active Top 19 pristine On3 USD targets. Using Social Fames and Industry Ratings, it accurately predicts and unlocks the remaining 81 pay-walled `LOCKED` athletes on the On3 leaderboard.
* **`train_cbbd_on3_model.py`**: The **Master Fusion Engine**. Performs aggressive Entity Resolution matching the returning College Veterans inside the On3 list into the massive CBBD Advanced Statistics SQLite database. Trains an array mapped entirely to `PER` and `Wikipedia Fame` gradients, completely projecting the USD valuation for the remaining ~10,000 NCAA athletes in the nation.
* **`train_aggregated_valuation_model.py`**: The legacy ML structure modeled against the anonymous Dryad CalMatters dataset pool rather than the superior pristine On3 targets.

## 3. Data Outputs & Databases
The physical stores containing the generated datasets.

* **`nil_warehouse.db`**: The unified SQLite structural database tracking the entire known universe of DI College Basketball athletes, Standings, and Wikipedia Fame metrics.
* **`on3_market_deals.csv`**: The exact output of the stealth web scraper, aggregating the Top 100 On3 targets.
* **`on3_predicted_market.csv`**: The unlocked CSV output proving the Top 100 values once the AI has simulated past the On3 paywall.
* **`cbbd_global_nil_market.csv`**: The ultimate generated file. Contains the absolute master list of ~10,000 NCAA athletes mapped natively to their perfectly modeled, theoretical USD Market contracts.

## 4. Requirements
* **`requirements.txt`**: The pip dependency logic handling `xgboost`, `scikit-learn`, `fuzzywuzzy`, and all analytical scrapers.
