# NIL Valuation Engine: HPC Deployment Guide

This guide details exactly how to transport the ETL pipeline developed in the `secondwind` workspace to your High-Performance Computing (HPC) cluster.

## 1. Files to Transfer
You must compress and move the following files and directories from your local WSL environment to the HPC:

### Required Code & Config
- `ingestion_pipeline.py` (The main ELT engine we built)
- `requirements.txt` (The python dependencies list)
- `todo_calmatters.txt` (Reminder notes for the machine learning feature engineering phase)

### Required Data Dictionaries (Static Priors)
Move these folders entirely, as `ingestion_pipeline.py` uses them for local CSV parsing:
- `dryaddata/`
- `data-nil-deals-main/`

### Optional/Excluded Files
- You do **not** need to transfer the PDFs, PDF artifacts, or R files unless you specifically plan to run R scripts on the HPC.
- You do **not** need to transfer `nil_warehouse.db`. The pipeline will automatically generate a fresh, clean database on the HPC upon first run.

## 2. Setting Up the HPC Environment
Once the files are unpacked on the cluster's scratch or project storage directory:

**Step A: Load Python Module**
Depending on your HPC setup (e.g., Slurm Environment), load a recent version of Python:
```bash
module load python/3.10  # (Or equivalent version installed on your cluster)
```

**Step B: Install Dependencies**
Create a virtual environment or simply install the requirements locally:
```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

**Step C: Set Environment Variables (Optional)**
If you manage to secure a SportsRadar API Key later, set it before running the script:
```bash
export SPORTRADAR_API_KEY="your_actual_key_here"
```

## 3. Running the Pipeline
You can run the script interactively or via a Slurm batch job. Before doing so, remember to remove the testing limit in the Python script to fetch the entire database!

**Important Code Edit Before Running:**
Open `ingestion_pipeline.py` and modify the ESPN limit parameter to pull all teams:
Change `team_ids = get_espn_teams(limit=5)` to `team_ids = get_espn_teams(limit=370)`.

**Interactive Run:**
```bash
python ingestion_pipeline.py
```

**Slurm Batch Job (`run_pipeline.sh`):**
If you wish to run the ingestion process over several hours (e.g., looping through all 350+ D1 teams without timing out), submit it as a background job:
```bash
#!/bin/bash
#SBATCH --job-name=NIL_Ingestion
#SBATCH --time=12:00:00
#SBATCH --mem=8G
#SBATCH --output=ingestion_logs.txt

source venv/bin/activate
python ingestion_pipeline.py
```
Submit using: `sbatch run_pipeline.sh`

## 4. Running the Machine Learning Engine
Once the `ingestion_pipeline.py` script finishes executing, it will have generated the fully populated `nil_warehouse.db`. You are now ready to run the ML valuation model.

The ML script connects natively to the database to extract the features, engineers the "Share of Team Payout" target metric, and trains a Gradient Boosting engine.

**Interactive Run:**
```bash
python train_aggregated_valuation_model.py
```

**Workflow Summary for HPC Execution:**
1. **First:** Run `python ingestion_pipeline.py` (Wait for it to pull live data and build the database).
2. **Second:** Run `python train_aggregated_valuation_model.py` (Train the AI on the new data and receive accuracy reports).
