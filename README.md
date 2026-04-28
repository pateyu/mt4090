# Miner Trailblazers NIL Market Intelligence & Valuation

Professional Division 1 Men's Basketball NIL Valuation Matrix for the 2025-26 season. Built for Miner Trailblazers.

## 📺 Visual Documentation

| Dashboard | ROI Matrix |
| :---: | :---: |
| ![Dashboard](screenshots/dashboard.png) | ![ROI Matrix](screenshots/roi_matrix.png) |

| Prospect Finder | Methodology Protocol |
| :---: | :---: |
| ![Prospect Finder](screenshots/prospect_finder.png) | ![Methodology](screenshots/methodology.png) |

### 📊 Key Metrics

## ⚡ Setup & Deployment

### 1. Universal Prerequisites
Install the following core managers if not present:
- **Python**: [Astral UV](https://docs.astral.sh/uv/getting-started/installation/)
- **Frontend**: [Bun](https://bun.sh/)

### 2. Environment Seeding
Create a `.env` file in the root directory:
```bash
# Obtain Bearer token from https://collegebasketballdata.com/
CBBD_API_KEY=your_bearer_token_here
```

### 3. Execution (One-Command Start)

#### 🧬 Valuation Engine (Backend)
```bash
cd valuation_engine
uv run uvicorn main:app --host 127.0.0.1 --port 8000 --reload
```

#### 🖥️ Scouting Terminal (Frontend)
```bash
cd dashboard_prototype
bun install
bun dev
```
Accessible at: `http://localhost:5173`

---

## 🧪 Methodology (MTV)

Miner Trailblazers Value (MTV) is a composite 0-99 rating defining offensive production and team-level impact. The logic is transparent and interactive via the **Protocol (Methodology)** view:

- **MTV**: The master composite grade.
- **PPP (Points Per Possession)**: The efficiency gold standard.
- **Market Alpha Score**: identifies NIL Arbitrage (Value/Cost).
- **Portal Risk**: Probability of transfer portal entry.

Full interactive weighting of "Atomic Weights" (PORPAG, Usage, TS%, etc.) is available via precision sliders.

## 📅 Roadmap / TODOs
- [ ] **ML Valuation Engine**: Integrate Random Forest/XGBoost models for more accurate price prediction.
- [ ] **Regression Modeling**: Statistically prove "Winning Basketball" traits via linear regression across the 2026 data.
- [ ] **Brand Velocity depth**: Integrate social media growth scrapers beyond Wikipedia views.


