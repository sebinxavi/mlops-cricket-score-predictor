# 🏏 MLOps Cricket Score Predictor

End-to-end MLOps pipeline that predicts IPL team innings totals using machine learning.

**Live:** [mlops.sebintech.com/ipl-prediction](https://mlops.sebintech.com/ipl-prediction)

## What It Does
- Predicts team total scores for any IPL 2026 match
- Uses 17 engineered features: team form, venue history, opponent record
- Auto-retrains nightly with latest match data
- Full schedule view with predictions for every upcoming match

## Tech Stack
| Component | Tool |
|-----------|------|
| ML Model | XGBoost |
| Data Source | Cricsheet.org (IPL 2007-2025) |
| Feature Engineering | Pandas (17 features) |
| Experiment Tracking | MLflow + PostgreSQL |
| API | FastAPI |
| Containerization | Docker Compose |
| Cloud Storage | AWS S3 (ap-south-1) |
| Web Server | Nginx + SSL |
| Automation | Cron (nightly retrain) |

## Model Performance
| Metric | Value |
|--------|-------|
| MAE | 26.4 runs |
| R² | 0.136 |
| Training Data | 2,346 team innings |
| Venue Averages | IPL 2025 season |

## API Endpoints
| Endpoint | Description |
|----------|-------------|
| GET /api/match/predict?team1=...&team2=...&venue=... | Predict match |
| GET /api/schedule | Full IPL 2026 schedule with predictions |
| GET /api/today | Today's match prediction |
| GET /api/teams | List all IPL teams |
| GET /api/venues | List all venues |
| GET /ipl-prediction | Frontend UI |
| GET /docs | Swagger API docs |

## Project Structure
    src/
      data/
        ingest.py            # Download + parse Cricsheet data
        features.py          # Feature engineering (16 features)
      models/
        train_team.py        # XGBoost training with MLflow
      api/
        app.py               # FastAPI application
        match_predictor.py   # Prediction engine
        schedule.py          # IPL 2026 schedule
        frontend.py          # HTML/CSS/JS frontend
    deployment/
      docker-compose.yml     # MLflow + PostgreSQL
    scripts/
      daily_refresh.sh       # Nightly cron: retrain + sync

## Quick Start
    git clone https://github.com/YOUR_USER/mlops-cricket-score-predictor.git
    cd mlops-cricket-score-predictor
    python3 -m venv venv && source venv/bin/activate
    pip install -r requirements.txt
    python -m src.data.ingest
    python -m src.data.features
    python -m src.models.train_team
    uvicorn src.api.app:app --host 0.0.0.0 --port 8000

## MLOps Skills Demonstrated
- Data pipeline (ingestion + feature engineering)
- Experiment tracking (MLflow)
- Model training with sample weighting
- Model serving (FastAPI REST API)
- Containerization (Docker Compose)
- Cloud storage (AWS S3 with IAM)
- Automated retraining (cron)
- Nginx reverse proxy + SSL

## Author
**Sebin** - Senior Data DevOps Engineer
- Website: [sebintech.com](https://sebintech.com)
- Live: [mlops.sebintech.com/ipl-prediction](https://mlops.sebintech.com/ipl-prediction)
