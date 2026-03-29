"""
Team Predictor v4 — venue averages from 2025, sample weights on recent seasons.
"""
import pandas as pd
import numpy as np
import mlflow
from xgboost import XGBRegressor
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
import joblib
import os


def build_team_features(data_path="data/processed/batting_innings.csv"):
    print("Building team features (2025 venue averages)...")
    df = pd.read_csv(data_path)

    team_innings = df.groupby(
        ["match_id", "season", "venue", "batting_team", "bowling_team", "innings"]
    ).agg(
        total_runs=("runs_scored", "sum"),
        total_balls=("balls_faced", "sum"),
        total_fours=("fours", "sum"),
        total_sixes=("sixes", "sum"),
        num_batsmen=("striker", "nunique"),
    ).reset_index()

    team_innings["run_rate"] = (
        team_innings["total_runs"] / (team_innings["total_balls"] / 6).replace(0, 1)
    ).round(2)
    team_innings["batting_first"] = (team_innings["innings"] == 1).astype(int)
    team_innings = team_innings.sort_values(["season", "match_id", "innings"]).reset_index(drop=True)

    print(f"   Total team innings: {len(team_innings):,}")

    # Team form
    grp = team_innings.groupby("batting_team")
    team_innings["team_avg_last5"] = grp["total_runs"].transform(lambda x: x.rolling(5, min_periods=1).mean().shift(1))
    team_innings["team_avg_last10"] = grp["total_runs"].transform(lambda x: x.rolling(10, min_periods=1).mean().shift(1))
    team_innings["team_career_avg"] = grp["total_runs"].transform(lambda x: x.expanding().mean().shift(1))
    team_innings["team_rr_last5"] = grp["run_rate"].transform(lambda x: x.rolling(5, min_periods=1).mean().shift(1))
    team_innings["team_form"] = (team_innings["team_avg_last5"] / team_innings["team_avg_last10"].replace(0, np.nan)).fillna(1.0)

    # vs Opponent
    ogrp = team_innings.groupby(["batting_team", "bowling_team"])
    team_innings["vs_opponent_avg"] = ogrp["total_runs"].transform(lambda x: x.expanding().mean().shift(1))
    team_innings["vs_opponent_matches"] = ogrp.cumcount()

    # Team at venue
    vgrp = team_innings.groupby(["batting_team", "venue"])
    team_innings["team_venue_avg"] = vgrp["total_runs"].transform(lambda x: x.expanding().mean().shift(1))
    team_innings["team_venue_matches"] = vgrp.cumcount()

    # VENUE AVERAGES: 2025 first, fallback 2024+2025, then all-time
    v_2025 = team_innings[team_innings["season"] == 2025]
    v_2024_25 = team_innings[team_innings["season"] >= 2024]

    va_2025 = v_2025.groupby("venue")["total_runs"].mean()
    va_2024 = v_2024_25.groupby("venue")["total_runs"].mean()
    va_all = team_innings.groupby("venue")["total_runs"].mean()

    vr_2025 = v_2025.groupby("venue")["run_rate"].mean()
    vr_2024 = v_2024_25.groupby("venue")["run_rate"].mean()
    vr_all = team_innings.groupby("venue")["run_rate"].mean()

    fi_2025 = v_2025[v_2025["innings"] == 1].groupby("venue")["total_runs"].mean()
    fi_2024 = v_2024_25[v_2024_25["innings"] == 1].groupby("venue")["total_runs"].mean()
    fi_all = team_innings[team_innings["innings"] == 1].groupby("venue")["total_runs"].mean()

    # Use 2025 if 5+ innings at that venue, else 2024+2025, else all-time
    v_counts = v_2025.groupby("venue").size()
    use_2025 = v_counts[v_counts >= 5].index

    venue_avg_final = va_2024.copy()
    venue_avg_final.update(va_2025[va_2025.index.isin(use_2025)])

    venue_rr_final = vr_2024.copy()
    venue_rr_final.update(vr_2025[vr_2025.index.isin(use_2025)])

    venue_fi_final = fi_2024.copy()
    venue_fi_final.update(fi_2025[fi_2025.index.isin(use_2025)])

    team_innings["venue_avg_total"] = team_innings["venue"].map(venue_avg_final).fillna(team_innings["venue"].map(va_all))
    team_innings["venue_avg_rr"] = team_innings["venue"].map(venue_rr_final).fillna(team_innings["venue"].map(vr_all))
    team_innings["venue_first_inn_avg"] = team_innings["venue"].map(venue_fi_final).fillna(team_innings["venue"].map(fi_all))

    # Opponent bowling
    bgrp = team_innings.groupby("bowling_team")
    team_innings["opp_bowling_avg"] = bgrp["total_runs"].transform(lambda x: x.expanding().mean().shift(1))
    team_innings["opp_bowling_last5"] = bgrp["total_runs"].transform(lambda x: x.rolling(5, min_periods=1).mean().shift(1))

    team_innings["team_total_matches"] = team_innings.groupby("batting_team").cumcount()

    # Sample weights
    weight_map = {2025: 4.0, 2024: 3.0, 2023: 2.5, 2022: 2.0, 2021: 1.5}
    team_innings["sample_weight"] = team_innings["season"].map(weight_map).fillna(1.0)

    team_innings = team_innings.dropna(subset=["team_career_avg", "team_avg_last5"])

    print(f"   After cleanup: {len(team_innings):,}")

    # Venue comparison
    print(f"\n   Venue averages: ALL-TIME vs 2025:")
    for v in sorted(va_2025.index):
        a = va_all.get(v, 0)
        n = venue_avg_final.get(v, 0)
        short = v[:35]
        print(f"     {short:35s} All: {a:5.0f} | 2025: {n:5.0f} | {n-a:+5.0f}")

    return team_innings


FEATURES = [
    "team_avg_last5", "team_avg_last10", "team_career_avg", "team_rr_last5", "team_form",
    "vs_opponent_avg", "vs_opponent_matches",
    "team_venue_avg", "venue_avg_total", "venue_avg_rr", "team_venue_matches",
    "opp_bowling_avg", "opp_bowling_last5",
    "team_total_matches", "batting_first", "venue_first_inn_avg", "season",
]
TARGET = "total_runs"


def train():
    print("Training Team Predictor v4...")
    team_data = build_team_features()

    for col in FEATURES:
        if team_data[col].isna().sum() > 0:
            team_data[col] = team_data[col].fillna(team_data[col].median())

    X = team_data[FEATURES]
    y = team_data[TARGET]
    weights = team_data["sample_weight"]

    X_train, X_test, y_train, y_test, w_train, w_test = train_test_split(
        X, y, weights, test_size=0.2, random_state=42)

    params = {
        "n_estimators": 500, "max_depth": 5, "learning_rate": 0.05,
        "subsample": 0.8, "colsample_bytree": 0.8,
        "reg_alpha": 0.5, "reg_lambda": 2.0, "random_state": 42,
    }

    mlflow.set_tracking_uri("http://localhost:5000")
    mlflow.set_experiment("ipl-team-total-predictor")

    with mlflow.start_run(run_name="team-v4-2025-venues"):
        mlflow.log_params(params)
        mlflow.log_param("venue_source", "2025 primary, 2024 fallback")
        mlflow.log_param("weights", "2025=4x 2024=3x 2023=2.5x")

        model = XGBRegressor(**params)
        model.fit(X_train, y_train, sample_weight=w_train,
                  eval_set=[(X_test, y_test)], verbose=100)

        y_pred = model.predict(X_test)
        mae = mean_absolute_error(y_test, y_pred)
        rmse = np.sqrt(mean_squared_error(y_test, y_pred))
        r2 = r2_score(y_test, y_pred)

        mlflow.log_metric("mae", round(mae, 2))
        mlflow.log_metric("rmse", round(rmse, 2))
        mlflow.log_metric("r2", round(r2, 4))

        os.makedirs("models", exist_ok=True)
        os.makedirs("reports", exist_ok=True)
        joblib.dump(model, "models/team_model.pkl")
        joblib.dump(FEATURES, "models/team_features.pkl")
        team_data.to_csv("data/processed/team_innings.csv", index=False)

        importance = pd.DataFrame({
            "feature": FEATURES, "importance": model.feature_importances_
        }).sort_values("importance", ascending=False)

        print(f"""
===================================================
Team Predictor v4 Results
===================================================
  Venue avgs from: 2025 (5+ innings) else 2024+2025
  Weights: 2025=4x, 2024=3x, 2023=2.5x
  Data: {len(team_data):,} innings

  MAE:  {mae:.1f} runs
  RMSE: {rmse:.1f} runs
  R2:   {r2:.4f}
===================================================
Top Features:
{importance.head(8).to_string(index=False)}
===================================================
        """)

    return model


if __name__ == "__main__":
    model = train()

    # Re-predict today's match with new model
    from src.api.match_predictor import MatchPredictor
    mp = MatchPredictor()
    r = mp.predict_match("Royal Challengers Bengaluru", "Sunrisers Hyderabad", "Chinnaswamy")
    t1 = r["team1"]
    t2 = r["team2"]
    print(f"\nRCB vs SRH re-prediction (v4):")
    print(f"  {t1['team']:35s} {t1['predicted_total']} ({t1['range_low']}-{t1['range_high']})  venue avg: {t1['venue_avg']}")
    print(f"  {t2['team']:35s} {t2['predicted_total']} ({t2['range_low']}-{t2['range_high']})  venue avg: {t2['venue_avg']}")
    print(f"  Actual: SRH 201, RCB 202")
