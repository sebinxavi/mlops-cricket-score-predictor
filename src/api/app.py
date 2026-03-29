from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse
from contextlib import asynccontextmanager
from datetime import datetime

from .match_predictor import MatchPredictor
from .schedule import get_todays_matches, get_upcoming_matches, get_next_match, format_match, IPL_2026_SCHEDULE
from .frontend import IPL_PREDICTION_PAGE

mp = None

@asynccontextmanager
async def lifespan(app: FastAPI):
    global mp
    print("🏏 Loading team model...")
    mp = MatchPredictor()
    print(f"   Teams loaded: {len(mp.get_teams())}")
    print("✅ API ready!")
    yield

app = FastAPI(
    title="🏏 IPL 2026 Score Predictor",
    description="Predict team innings totals for any IPL 2026 match.",
    version="v2-team-totals",
    lifespan=lifespan,
)
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])


@app.get("/health")
def health():
    return {"status": "healthy", "model": "team-total-v2", "teams": len(mp.get_teams()) if mp else 0}


@app.get("/api/teams")
def get_teams():
    return {"teams": mp.get_teams()}


@app.get("/api/venues")
def get_venues():
    return {"venues": mp.get_venues()}


@app.get("/api/match/predict")
def predict_match(team1: str = "Chennai Super Kings", team2: str = "Mumbai Indians", venue: str = "Wankhede"):
    return mp.predict_match(team1, team2, venue)


@app.get("/api/schedule")
def get_schedule():
    results = []
    for m in IPL_2026_SCHEDULE:
        match_info = format_match(m)
        try:
            pred = mp.predict_match(m[2], m[3], m[4])
            match_info["predictions"] = {
                "team1_total": pred["team1"]["predicted_total"],
                "team2_total": pred["team2"]["predicted_total"],
                "team1_range": str(pred["team1"]["range_low"]) + "-" + str(pred["team1"]["range_high"]),
                "team2_range": str(pred["team2"]["range_low"]) + "-" + str(pred["team2"]["range_high"]),
                "team1_form": pred["team1"]["form"],
                "team2_form": pred["team2"]["form"],
                "predicted_winner": pred["predicted_winner"],
                "win_confidence": pred.get("win_confidence", 50),
                "closeness": pred["closeness"],
            }
        except:
            match_info["predictions"] = None
        results.append(match_info)
    return {"season": "IPL 2026", "total_matches": len(results), "matches": results}


@app.get("/api/today")
def todays_match():
    matches = get_todays_matches()
    if not matches:
        next_m = get_next_match()
        if next_m:
            info = format_match(next_m)
            pred = mp.predict_match(next_m[2], next_m[3], next_m[4])
            return {"today": None, "next_match": {**info, "prediction": pred}}
        return {"today": None, "next_match": None}
    results = []
    for m in matches:
        info = format_match(m)
        pred = mp.predict_match(m[2], m[3], m[4])
        results.append({**info, "prediction": pred})
    return {"today": results}


@app.get("/api/upcoming")
def upcoming(n: int = 5):
    matches = get_upcoming_matches(n)
    results = []
    for m in matches:
        info = format_match(m)
        try:
            pred = mp.predict_match(m[2], m[3], m[4])
            info["team1_predicted"] = pred["team1"]["predicted_total"]
            info["team2_predicted"] = pred["team2"]["predicted_total"]
            info["predicted_winner"] = pred["predicted_winner"]
            info["closeness"] = pred["closeness"]
        except:
            pass
        results.append(info)
    return {"upcoming": results}


@app.get("/ipl-prediction", response_class=HTMLResponse)
def ipl_page():
    return IPL_PREDICTION_PAGE


@app.get("/", response_class=HTMLResponse)
def home():
    return IPL_PREDICTION_PAGE
