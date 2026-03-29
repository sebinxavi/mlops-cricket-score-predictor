#!/bin/bash
# Daily IPL data refresh — runs after midnight IST
# Re-downloads Cricsheet data, rebuilds features, retrains model, restarts API

set -euo pipefail
PROJECT="$HOME/ipl-mlops"
LOG="$PROJECT/logs/refresh_$(date +%Y%m%d).log"
mkdir -p $PROJECT/logs

cd $PROJECT
source venv/bin/activate

echo "═══ Daily Refresh — $(date) ═══" | tee $LOG

# Step 1: Re-download latest data from Cricsheet
echo "[1/6] Downloading latest IPL data..." | tee -a $LOG
rm -f data/raw/ipl_csv2.zip
python -m src.data.ingest 2>&1 | tee -a $LOG

# Step 2: Rebuild features
echo "[2/6] Rebuilding features..." | tee -a $LOG
python -m src.data.features 2>&1 | tee -a $LOG

# Step 3: Rebuild venue averages from latest data
echo "[3/6] Updating venue averages..." | tee -a $LOG
python3 << 'VENUES'
import pandas as pd
df = pd.read_csv("data/processed/batting_innings.csv")
ti = df.groupby(["match_id","season","venue","batting_team","bowling_team","innings"]).agg(
    total_runs=("runs_scored","sum")).reset_index()
v2025 = ti[ti["season"]==2025]
v2026 = ti[ti["season"]==2026]
v_recent = ti[ti["season"]>=2025]
va_2026 = v2026.groupby("venue")["total_runs"].mean()
va_2025 = v2025.groupby("venue")["total_runs"].mean()
va_recent = v_recent.groupby("venue")["total_runs"].mean()
va_all = ti.groupby("venue")["total_runs"].mean()
# Use 2026 if 5+ innings, else 2025, else all
c26 = v2026.groupby("venue").size()
use26 = c26[c26>=5].index
final = va_2025.copy()
final.update(va_2026[va_2026.index.isin(use26)])
# For new 2026-only venues, add them
for v in va_2026.index:
    if v not in final.index:
        final[v] = va_2026[v]
result = pd.DataFrame({"venue":final.index,"avg_total":final.values.round(1),
    "source":["2026" if v in use26 else "2025" for v in final.index]})
result.to_csv("data/processed/venue_averages.csv",index=False)
print(f"   Updated {len(result)} venue averages")
if len(v2026) > 0:
    print(f"   IPL 2026 innings found: {len(v2026)}")
VENUES
echo "   Done" | tee -a $LOG

# Step 4: Retrain model
echo "[4/6] Retraining model..." | tee -a $LOG
python -m src.models.train_team 2>&1 | tee -a $LOG

# Step 5: Sync to S3
echo "[5/6] Syncing to S3..." | tee -a $LOG
aws s3 sync data/processed/ s3://ipl-mlops-sebin/processed-data/ --quiet
aws s3 cp models/team_model.pkl s3://ipl-mlops-sebin/models/team_model_$(date +%Y%m%d).pkl --quiet
aws s3 cp models/team_model.pkl s3://ipl-mlops-sebin/models/team_model_latest.pkl --quiet
echo "   Synced" | tee -a $LOG

# Step 6: Restart API
echo "[6/6] Restarting API..." | tee -a $LOG
pkill -f uvicorn 2>/dev/null
sleep 2
nohup uvicorn src.api.app:app --host 127.0.0.1 --port 8000 > logs/api.log 2>&1 &
sleep 8

# Verify
if curl -sf http://localhost:8000/health > /dev/null; then
    echo "✅ API healthy!" | tee -a $LOG
else
    echo "❌ API failed to start!" | tee -a $LOG
fi

echo "═══ Refresh complete — $(date) ═══" | tee -a $LOG
